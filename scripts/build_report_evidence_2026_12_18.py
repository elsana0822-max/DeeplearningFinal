#!/usr/bin/env python3
"""Independent post-analysis of stored source bytes; never trains, docks or edits originals."""
from pathlib import Path
import io, csv, json, hashlib, zipfile, shutil, math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors, rdMolDescriptors, Lipinski, Draw, rdMolAlign
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"experiment/report_evidence_2026-12-18"
OUT.mkdir(parents=True,exist_ok=True)
FIG=OUT/"figures"; FIG.mkdir(exist_ok=True)
sources={}; checks={}; artifacts={}
def check(label, ok):
    checks[label]=bool(ok)
    if not ok: raise AssertionError(label)
def sha(data): return hashlib.sha256(data).hexdigest()
def record(label,data): sources[label]={"sha256":sha(data),"bytes":len(data)}; return data
manifest=list(csv.DictReader((ROOT/"ARTIFACT_MANIFEST.csv").open(encoding="utf-8-sig",newline="")))
def original(path):
    rows=[r for r in manifest if r["stored_path"]==path]
    check("unique archive entry: "+path,len(rows)==1)
    row=rows[0]
    with zipfile.ZipFile(ROOT/"experiment/original_run_zips"/row["origin_zip"]) as z: data=z.read(row["original_path"])
    check("original hash: "+path,sha(data)==row["sha256"] and len(data)==int(row["bytes"]))
    return record(path,data)
def read(path): return record(path,(ROOT/path).read_bytes())
def table(path, archived=False): return pd.read_csv(io.BytesIO(original(path) if archived else read(path)))
def obj(path,archived=False): return json.loads(original(path) if archived else read(path))
def save(name,fig):
    p=FIG/name; fig.savefig(p,dpi=240,bbox_inches="tight",facecolor="white"); plt.close(fig)
    artifacts[name]={"sha256":sha(p.read_bytes()),"bytes":p.stat().st_size}
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False})
rfdir="experiment/results/strict_v600e_rf/"
gdir="experiment/results/gnn_strict_v600e/"
mdir="experiment/results/solubility_mlp/"
r=table(rfdir+"strict_v600e_scaffold_split_and_predictions.csv",True)
g=table(gdir+"predictions.csv",True)
rm=obj(rfdir+"rf_baseline_metrics.json",True)
gm=obj(gdir+"gnn_metrics.json",True)
mm=obj(mdir+"solubility_mlp_metrics.json",True)
r=r[r.split=="test"];g=g[g.split=="test"]
check("RF and GNN test rows 45 each",len(r)==len(g)==45)
check("unique and identical test SMILES",r.smiles.is_unique and g.smiles.is_unique and set(r.smiles)==set(g.smiles))
m=r[["smiles","pIC50","rf_prediction_pIC50"]].merge(g[["smiles","actual_pIC50","prediction_pIC50"]],on="smiles",validate="one_to_one")
check("identical measured target",np.allclose(m.pIC50,m.actual_pIC50))
metrics={}
def metric(y,p):
    return {"n":len(y),"mae":float(mean_absolute_error(y,p)),"rmse":float(mean_squared_error(y,p)**.5),"r2":float(r2_score(y,p))}
for name,col,saved in [("RF","rf_prediction_pIC50",rm["metrics"]["RF_test"]),("GCN","prediction_pIC50",gm["metrics"]["test"])]:
    met=metric(m.pIC50,m[col]); metrics[name]=met
    check(name+" metrics match archive",all(np.isclose(met[k],saved[k] if k in saved else saved[k.upper()],rtol=1e-6,atol=1e-7) for k in ["mae","rmse","r2"]))
fig,axs=plt.subplots(1,2,figsize=(9,4.2),sharex=True,sharey=True)
v=m[["pIC50","rf_prediction_pIC50","prediction_pIC50"]].values
lo,hi=np.floor(v.min()),np.ceil(v.max())
for ax,name,col,c in zip(axs,["RF","GCN"],["rf_prediction_pIC50","prediction_pIC50"],["#245a83","#b56535"]):
    ax.scatter(m.pIC50,m[col],s=28,alpha=.8,color=c,edgecolors="white",linewidth=.4)
    ax.plot([lo,hi],[lo,hi],"--",color="gray",lw=1)
    ax.set(xlim=(lo,hi),ylim=(lo,hi),aspect="equal",xlabel="Measured pIC50",title=f"{name} | n=45")
    z=metrics[name];ax.text(.04,.95,f"MAE {z['mae']:.3f}\nRMSE {z['rmse']:.3f}\nR² {z['r2']:.3f}",transform=ax.transAxes,va="top",bbox=dict(facecolor="white",edgecolor="none",alpha=.9))
axs[0].set_ylabel("Predicted pIC50")
fig.suptitle("Identical scaffold-held-out test set")
save("rf_gcn_measured_vs_predicted.png",fig)
m.to_csv(OUT/"matched_test45_predictions.csv",index=False)
# GCN and ESOL training history from original archive, preserve actual metric names.
for tag,folder in [("gcn",gdir),("esol",mdir)]:
    h=table(folder+"training_history.csv",True)
    ep=next((c for c in h if c.lower()=="epoch"),None)
    check(tag+" epoch column",ep is not None)
    cols=[c for c in h if c!=ep and pd.api.types.is_numeric_dtype(h[c]) and any(s in c.lower() for s in ("loss","mae","rmse"))]
    check(tag+" actual history metrics",len(cols)>0)
    fig,axs=plt.subplots(len(cols),1,figsize=(7,max(2.4,1.9*len(cols))),squeeze=False,sharex=True)
    for ax,c in zip(axs[:,0],cols):
        ax.plot(h[ep],h[c],color="#245a83",lw=1.7);ax.set_ylabel(c.replace("_"," "));ax.grid(alpha=.18)
    axs[-1,0].set_xlabel("Epoch");fig.suptitle(tag.upper()+" saved training history")
    fig.tight_layout();save(tag+"_training_history.png",fig)
    h.to_csv(OUT/(tag+"_training_history.csv"),index=False)
# ESOL actual test scatter from verified original (not a synthetic reconstruction).
b=original(mdir+"esol_test_scatter.png");(FIG/"esol_test_scatter_original.png").write_bytes(b)
artifacts["esol_test_scatter_original.png"]={"sha256":sha(b),"bytes":len(b)}
fig,ax=plt.subplots(figsize=(5.5,3.2))
test=mm["metrics"]["test"]
vals=[test["train_mean_baseline_mae"],test["mae"]]
bars=ax.bar(["Train-mean baseline","ESOL MLP"],vals,color=["#9ca3af","#245a83"],width=.55)
ax.bar_label(bars,fmt="%.3f",padding=4);ax.set(ylabel="MAE (logS)",ylim=(0,max(vals)*1.2),title="ESOL held-out test (n=36)")
save("esol_test_mae_baseline.png",fig)
# Candidate and analogue independent chemistry, not reading the existing interpretation as truth.
base="experiment/screening/independent_chembl/gnina_pilot/final_selection/"
seeds=table(base+"balanced_followup_shortlist.csv")
desc=table(base+"structure_evidence/structure_descriptors.csv").set_index("molecule_chembl_id")
anal=table("experiment/results/mol2mol_gnina_22/analysis/integrated_20_analogue_scorecard.csv")
patterns={"ester":"[CX3](=[OX1])[OX2H0][#6]","methyl_ester":"[CX3](=[OX1])[OX2H0][CH3]","ketone":"[CX3](=[OX1])([#6])[#6]","alcohol":"[OX2H][CX4]","secondary_alcohol":"[CX4;H1]([OX2H])([#6])[#6]","tertiary_alcohol":"[CX4;H0]([OX2H])([#6])([#6])[#6]","secondary_amine_nonamide":"[NX3;H1;!$(NC=O)]([#6])[#6]","carbon_carbon_double_bond":"[CX3]=[CX3]","tert_butyl":"[CX4]([CH3])([CH3])[CH3]","carboxylic_acid":"[CX3](=[OX1])[OX2H]","triazole":"[nH]1nc nc1".replace(" ",""),"furan":"c1ccco1"}
# Explicit triazole pattern follows the stored aromatic ring's atom sequence.
patterns["triazole"]="c1nc[nH]n1"
def chemistry(id,s):
    mol=Chem.MolFromSmiles(s);check(id+" valid",mol is not None)
    centers=Chem.FindMolChiralCenters(mol,includeUnassigned=True,useLegacyImplementation=False)
    Chem.AssignStereochemistry(mol,cleanIt=True,force=True)
    print(id,"double bond stereo",[(b.GetIdx(),str(b.GetStereo())) for b in mol.GetBonds() if b.GetBondType()==Chem.BondType.DOUBLE],flush=True)
    d={"id":id,"smiles":s,"formula":rdMolDescriptors.CalcMolFormula(mol),"MW":Descriptors.MolWt(mol),"HBD":Lipinski.NumHDonors(mol),"HBA":Lipinski.NumHAcceptors(mol),"ring_sizes":sorted(map(len,mol.GetRingInfo().AtomRings())),"assigned_centers":sum(c!="?" for _,c in centers),"unassigned_centers":sum(c=="?" for _,c in centers),"tetrahedral_centers":centers,"assigned_alkene_E_Z_bonds":sum(b.GetStereo() in (Chem.BondStereo.STEREOE,Chem.BondStereo.STEREOZ,Chem.BondStereo.STEREOCIS,Chem.BondStereo.STEREOTRANS) for b in mol.GetBonds()),"groups":{}}
    for key,smarts in patterns.items():
        query=Chem.MolFromSmarts(smarts);check("SMARTS "+key,query is not None)
        hits=mol.GetSubstructMatches(query)
        d["groups"][key]={"count":len(hits),"matches":[list(a) for a in hits]}
    d["ketone_carbon_in_ring"]=[mol.GetAtomWithIdx(x[0]).IsInRing() for x in mol.GetSubstructMatches(Chem.MolFromSmarts(patterns["ketone"]))]
    return mol,d
structures={};mols={}
for _,row in seeds.iterrows():
    id=row.molecule_chembl_id
    mol,d=chemistry(id,row.canonical_smiles);structures[id]=d;mols[id]=mol
    old=desc.loc[id]
    for key,field in [("formula","molecular_formula"),("HBD","HBD"),("HBA","HBA"),("assigned_centers","assigned_tetrahedral_centers"),("unassigned_centers","unassigned_tetrahedral_centers"),("assigned_alkene_E_Z_bonds","assigned_alkene_E_Z_bonds")]:
        check(id+" "+key,d[key]==old[field])
    check(id+" MW",np.isclose(d["MW"],row.mw,atol=.001))
    for key in patterns:
        field="functional_group_"+key
        if field in old:check(id+" "+key,d["groups"][key]["count"]==old[field])
check("7312 no ring ketone or methyl ester",structures["CHEMBL7312"]["groups"]["ketone"]["count"]==0 and structures["CHEMBL7312"]["groups"]["methyl_ester"]["count"]==0)
check("266979 ring ketone",structures["CHEMBL266979"]["ketone_carbon_in_ring"]==[True])
selected=anal[anal.both_rank1_docking_directions_better.astype(str).str.lower()=="true"]
check("three jointly improved analogue rows",len(selected)==3)
for _,row in selected.iterrows():
    id=row.generated_id
    mol,d=chemistry(id,row.canonical_isomeric_smiles);structures[id]=d;mols[id]=mol
    check(id+" affinity delta",np.isclose(row.actual_GNINA_rank1_affinity_kcal_mol-row.current_seed_rank1_affinity_kcal_mol,row.delta_rank1_affinity_kcal_mol_vs_current_seed) and row.delta_rank1_affinity_kcal_mol_vs_current_seed<0)
    check(id+" CNN delta",np.isclose(row.actual_GNINA_rank1_cnn_pose_score-row.current_seed_rank1_cnn_pose_score,row.delta_rank1_CNNpose_vs_current_seed) and row.delta_rank1_CNNpose_vs_current_seed>0)
    check(id+" GNN lower",row.delta_predicted_GNN_pIC50<0)
    pic=Draw.MolsToGridImage([mols[row.seed_chembl_id],mol],molsPerRow=2,subImgSize=(540,340),legends=[row.seed_chembl_id,id])
    name=id+"_seed_comparison.png";pic.save(FIG/name);artifacts[name]={"sha256":sha((FIG/name).read_bytes()),"bytes":(FIG/name).stat().st_size}
a=structures["M2M_CHEMBL7312_0001"];b=structures["M2M_CHEMBL266979_0002"];c=structures["M2M_CHEMBL7312_0010"]
check("0001 triazole replaces tert-butyl",a["groups"]["triazole"]["count"]==1 and a["groups"]["tert_butyl"]["count"]==0)
check("0002 terminal carboxylic acid",b["groups"]["carboxylic_acid"]["count"]==1 and b["groups"]["methyl_ester"]["count"]==0 and b["ketone_carbon_in_ring"]==[True])
check("0010 seven-member ring and furan",c["ring_sizes"]==[5,7] and c["groups"]["furan"]["count"]==1)
(OUT/"independent_structure_audit.json").write_text(json.dumps(structures,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
cols=["generated_id","seed_chembl_id","canonical_isomeric_smiles","delta_rank1_affinity_kcal_mol_vs_current_seed","delta_rank1_CNNpose_vs_current_seed","delta_predicted_GNN_pIC50","delta_predicted_logS","delta_ADMET_AI__AMES_predicted_positive_score","delta_ADMET_AI__hERG_predicted_positive_score","delta_ADMET_AI__DILI_predicted_positive_score","delta_ADMET_AI__ClinTox_predicted_positive_score"]
selected[cols].to_csv(OUT/"three_analogue_comparisons.csv",index=False)
# Real coordinates in their original common receptor frame, no molecular re-embedding.
red="experiment/results/gnina_redocking/"
pbase="experiment/results/gnina_candidates_20/final_original/"
rest=obj(pbase+"RESTORATION_MANIFEST.json")
def docking(path):
    data=read(pbase+path)
    row=next(x for x in rest["original_file_hashes"] if x["path"]==path)
    check("docking source hash "+path,sha(data)==row["sha256"] and len(data)==row["size_bytes"])
    return data
def sdf(data,label):
    mols=list(Chem.ForwardSDMolSupplier(io.BytesIO(data),removeHs=True))
    check(label+" all SDF entries readable",len(mols)>0 and all(m is not None and m.GetNumConformers()==1 for m in mols))
    return mols
native=sdf(original(red+"5i4_bound_B_801.sdf"),"native")[0]
redocked=sdf(original(red+"5i4_redocked.sdf"),"redocked")
check("five redocked poses",len(redocked)==5)
rmsd=rdMolAlign.CalcRMS(native,redocked[0])
check("native rank1 RMSD",np.isclose(rmsd,.40759637792465386,atol=1e-4))
receptor=original(red+"receptor_B.pdb")
check("same receptor bytes",sha(receptor)==sha(docking("reference/receptor_B.pdb")))
poses={}
for id in mols:
    if not id.startswith("CHEMBL"):continue
    ps=sdf(docking("docked_poses/"+id+".sdf"),id)
    check(id+" five docked poses",len(ps)==5)
    poses[id]=ps[0]
    check(id+" rank1 connectivity",Chem.MolToSmiles(ps[0],isomericSmiles=False)==Chem.MolToSmiles(mols[id],isomericSmiles=False))
def xyz(m):return np.asarray(m.GetConformer().GetPositions())
atoms=[];cas=[]
for line in receptor.decode().splitlines():
    if not line.startswith("ATOM  "):continue
    element=line[76:78].strip() or line[12:16].strip()[0]
    if element.upper()=="H":continue
    pos=np.array([float(line[30:38]),float(line[38:46]),float(line[46:54])])
    res=(line[21:22],line[22:27],line[17:20])
    atoms.append((pos,res))
    if line[12:16].strip()=="CA":cas.append((pos,res))
check("receptor has CA coordinates",len(cas)>200)
allxyz=np.concatenate([xyz(native),xyz(redocked[0])]+[xyz(v) for v in poses.values()])
center=(allxyz.min(0)+allxyz.max(0))/2
extent=max((allxyz.max(0)-allxyz.min(0))/2)+4
coords=np.array([p for p,res in atoms])
distance=np.linalg.norm(coords[:,None,:]-allxyz[None,:,:],axis=2).min(1)
pocket=coords[distance<=4.5]
check("receptor pocket atoms present",len(pocket)>0)
colors={"O":"#c53535","N":"#315bb0","S":"#c59b18"}
def ligand(ax,m,color,alpha=1):
    p=xyz(m)
    for bond in m.GetBonds():
        a,b=bond.GetBeginAtomIdx(),bond.GetEndAtomIdx()
        ax.plot(*p[[a,b]].T,color=color,lw=2.2,alpha=alpha,zorder=5)
    ax.scatter(*p.T,c=[colors.get(a.GetSymbol(),color) for a in m.GetAtoms()],s=20,alpha=alpha,depthshade=False)
def view(ax):
    # C-alpha trace only; disconnect gaps. Close-up of native-frame pocket.
    for (p,r),(q,s) in zip(cas,cas[1:]):
        if r[0]==s[0] and np.linalg.norm(p-q)<4.6 and max(np.linalg.norm(p-center),np.linalg.norm(q-center))<extent*1.7:
            ax.plot(*np.array([p,q]).T,color="#b2b9c1",lw=1.1,alpha=.7)
    ax.scatter(*pocket.T,color="#8995a3",s=8,alpha=.16,depthshade=False)
    ax.set(xlim=(center[0]-extent,center[0]+extent),ylim=(center[1]-extent,center[1]+extent),zlim=(center[2]-extent,center[2]+extent))
    ax.set_box_aspect((1,1,1));ax.view_init(elev=24,azim=-58);ax.set_axis_off()
for id,ms,ttl in [("reference_redocking",[(native,"#2a8a78"),(redocked[0],"#ad62bb")],f"5I4 native vs rank-1 redocked | RMSD {rmsd:.3f} Å")]+[(id,[(native,"#2a8a78"),(pose,"#d18c28")],id+" | actual GNINA rank-1 pose") for id,pose in poses.items()]:
    fig=plt.figure(figsize=(6.8,6));ax=fig.add_subplot(111,projection="3d");view(ax)
    for m,col in ms:ligand(ax,m,col)
    ax.set_title(ttl,pad=4)
    ax.legend(handles=[Line2D([0],[0],color="#2a8a78",lw=2,label="Native 5I4"),Line2D([0],[0],color=ms[1][1],lw=2,label="Redocked 5I4" if id=="reference_redocking" else "Rank-1 candidate"),Line2D([0],[0],color="#8995a3",lw=2,label="Receptor Cα trace / local atoms")],loc="lower center",bbox_to_anchor=(.5,.01),frameon=False,fontsize=9)
    save(id+"_3d_pocket.png",fig)
summary={"status":"PASS_DERIVED_EVIDENCE_NOT_NEW_EXPERIMENT","rdkit_version":rdBase.rdkitVersion,"checks":checks,"check_count":len(checks),"metrics_recomputed":metrics,"redocking_rmsd_no_alignment_A":rmsd,"pocket_atom_count":len(pocket),"source_hashes":sources,"figures":artifacts,"limitations":["3D plots show actual stored heavy-atom coordinates and C-alpha trace, not molecular surface, new docking or binding validation.","RF/GCN metrics recomputed from original archived predictions, not independent retraining.","All structure descriptions are connectivity observations, not SAR or experimental activity."]}
(OUT/"audit.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print(summary["status"],len(checks),"checks",len(artifacts),"figures")

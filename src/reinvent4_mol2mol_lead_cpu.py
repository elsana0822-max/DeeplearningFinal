#!/usr/bin/env python3
"""Official REINVENT4 Mol2Mol analogue sampling from the TWO actual shortlisted leads.

This is a new seed-conditioned exploration of CHEMBL7312 and CHEMBL266979;
previous REINVENT de-novo / BRAF-train-only TL runs were NOT seeded by these two.
No false measured BRAF potency or generated-compound GNINA docking claims.
"""
from pathlib import Path
from collections import Counter
import os,sys,json,hashlib,subprocess,shutil,time,traceback,datetime
import requests,pandas as pd
from rdkit import Chem,DataStructs,rdBase
from rdkit.Chem import Descriptors,Crippen,Lipinski,rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"experiment/results/reinvent4_lead_mol2mol";OUT.mkdir(parents=True,exist_ok=True)
WORK=Path(os.getenv("RUNNER_TEMP","/tmp"))/"reinvent4_braf_lead_mol2mol"
UPSTREAM="https://github.com/MolecularAI/REINVENT4.git"
PINNED_GIT_SHA="80a8d21aefd9c0d3ec806377522effb30cfca12a"
ZENODO="https://zenodo.org/api/records/20701824"
PRIOR_CHOICES=("mol2mol_medium_similarity.prior","pubchem_ecfp4_with_count_with_rank_reinvent4_dict_voc.prior")
SEED_IDS=("CHEMBL7312","CHEMBL266979")

def checksum(path,name="sha256"):
    h=hashlib.new(name)
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()

def step(name,args,cwd=None,timeout=600):
    print("STEP",name,flush=True)
    p=subprocess.run(args,cwd=cwd,capture_output=True,text=True,timeout=timeout)
    (OUT/(name+".stdout.log")).write_text(p.stdout,encoding="utf-8")
    (OUT/(name+".stderr.log")).write_text(p.stderr,encoding="utf-8")
    if p.returncode:raise RuntimeError(name+" failed exit="+str(p.returncode)+" "+p.stderr[-2400:])
    return p.stdout

def get_prior(target):
    with requests.get(ZENODO,timeout=(20,90)) as response:
        response.raise_for_status();info=response.json()
    record_id=info.get("id")
    if str(record_id)!="20701824":raise RuntimeError("Zenodo record ID unexpected")
    files={x.get("key"):x for x in info.get("files",[])}
    filename=next((name for name in PRIOR_CHOICES if name in files),None)
    if filename is None:
        raise RuntimeError("Official Mol2Mol prior absent from pinned Zenodo record; present files: "+str(sorted(files)))
    entry=files[filename]
    # Most Zenodo file records provide checksum as md5:<hex>
    digest=entry.get("checksum","")
    if not digest.startswith("md5:"):raise RuntimeError("Zenodo did not publish a verifiable MD5 for Mol2Mol prior")
    url=entry.get("links",{}).get("self") or "https://zenodo.org/records/20701824/files/"+filename+"?download=1"
    if not url.startswith(("https://zenodo.org/","https://zenodo.org/api/","https://zenodo.org/records/")):
        raise RuntimeError("Invalid prior download origin")
    with requests.get(url,stream=True,timeout=(30,180)) as response:
        response.raise_for_status()
        with target.open("wb") as out:
            total=0
            for block in response.iter_content(1024*1024):
                if block:
                    out.write(block);total+=len(block)
                    if total>300_000_000:raise RuntimeError("Abnormally large prior")
    if target.stat().st_size != int(entry.get("size",0)) or checksum(target,"md5")!=digest.split(":",1)[1]:
        raise RuntimeError("Mol2Mol prior size/checksum mismatch")
    return {"filename":filename,"source_url":url,"size_bytes":target.stat().st_size,
            "md5":checksum(target,"md5"),"sha256":checksum(target),"zenodo_record_id":record_id}

def molecules(path,column):
    d=pd.read_csv(path,usecols=[column])
    return set(d[column].dropna().astype(str))

def run():
    if WORK.exists():shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    source=ROOT/"experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv"
    if not source.is_file():raise RuntimeError("Missing real final screening 20 scorecard")
    df=pd.read_csv(source)
    shortlisted=df[df.molecule_chembl_id.isin(SEED_IDS)]
    if set(shortlisted.molecule_chembl_id)!=set(SEED_IDS) or len(shortlisted)!=2:
        raise RuntimeError("Final two target leads not found exactly")
    if not (shortlisted.gnina_dock_status=="DOCK_SUCCESS").all():raise RuntimeError("Seed lead docking not real")
    byid={r.molecule_chembl_id:str(r.canonical_smiles) for r in shortlisted.itertuples()}
    seeds=OUT/"seed_final_two_screening_leads.smi"
    seeds.write_text("\n".join(byid[k]+"\t"+k for k in SEED_IDS)+"\n",encoding="utf-8")
    # Exclude all existing development/test and independent candidate/library molecules.
    strict=ROOT/"experiment/results/strict_v600e_rf/strict_v600e_scaffold_split_and_predictions.csv"
    ch=ROOT/"experiment/screening/independent_chembl/candidate_library.csv"
    if not strict.is_file() or not ch.is_file():
        raise RuntimeError("Original data missing. Run scripts/restore_and_verify.py first.")
    banned=molecules(strict,"smiles")|molecules(ch,"canonical_smiles")|set(byid.values())
    # Also record overlap to prior and BRAF-TL generated datasets.
    for dirname in ("reinvent4_cpu","reinvent4_tl_cpu"):
        file=ROOT/f"experiment/results/{dirname}/generated_qc_candidates.csv"
        if file.is_file():banned |= molecules(file,"canonical_smiles")
    repo=WORK/"REINVENT4"
    step("git_clone",["git","clone","--depth","1","--branch","v4.8",UPSTREAM,str(repo)],timeout=180)
    commit=step("git_rev",["git","rev-parse","HEAD"],cwd=repo).strip()
    if commit != PINNED_GIT_SHA:raise RuntimeError("Unpinned upstream REINVENT4 version")
    step("cpu_install",[sys.executable,"install.py","cpu","-d","none"],cwd=repo,timeout=1700)
    step("cli_preflight",["reinvent","--help"],cwd=repo,timeout=150)
    model=WORK/"mol2mol.prior";prior=get_prior(model)
    sampled=OUT/"raw_mol2mol_lead_analogues.csv"
    cfg=WORK/"mol2mol_leads.toml"
    cfg.write_text('run_type = "sampling"\ndevice = "cpu"\n[parameters]\n'+
         f'model_file = "{model}"\nsmiles_file = "{seeds}"\n'+
         f'output_file = "{sampled}"\n'+
         'num_smiles = 48\nsample_strategy = "multinomial"\n'+
         'temperature = 1.0\nunique_molecules = true\nrandomize_smiles = true\n')
    shutil.copy2(cfg,OUT/"actual_mol2mol_sampling.toml")
    step("real_mol2mol_sampling",["reinvent",str(cfg),"-l",str(OUT/"mol2mol_runtime.log"),"-s","42"],cwd=repo,timeout=1400)
    if not sampled.is_file():raise RuntimeError("REINVENT4 Mol2Mol returned no output file")
    output=pd.read_csv(sampled)
    if not {"SMILES","Input_SMILES"}.issubset(output):
        raise RuntimeError("REINVENT Mol2Mol output lacks input-to-generated provenance")
    src_to_id={Chem.MolToSmiles(Chem.MolFromSmiles(s),isomericSmiles=True):id for id,s in byid.items()}
    fpgen=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=2048)
    original_fps={cid:fpgen.GetFingerprint(Chem.MolFromSmiles(smi)) for cid,smi in byid.items()}
    counts=Counter();seen=set();per_scaffold=Counter();clean=[]
    for row in output.itertuples(index=False):
        counts["raw_model_rows"]+=1
        smi=str(row.SMILES)
        source_smi=str(row.Input_SMILES)
        source_mol=Chem.MolFromSmiles(source_smi)
        if source_mol is None:counts["unrecognized_seed"]+=1;continue
        source_canon=Chem.MolToSmiles(source_mol,isomericSmiles=True)
        cid=src_to_id.get(source_canon)
        if cid is None:counts["unrecognized_seed"]+=1;continue
        mol=Chem.MolFromSmiles(smi)
        if mol is None or len(Chem.GetMolFrags(mol))!=1:
            counts["invalid_or_multicomponent"]+=1;continue
        canon=Chem.MolToSmiles(mol,isomericSmiles=True)
        if canon in banned:counts["previously_known_or_seed"]+=1;continue
        if canon in seen:counts["duplicate_generated"]+=1;continue
        mw=Descriptors.MolWt(mol);lp=Crippen.MolLogP(mol)
        hbd=Lipinski.NumHDonors(mol);hba=Lipinski.NumHAcceptors(mol)
        ro5=sum((mw>500,lp>5,hbd>5,hba>10))
        if ro5>1:counts["ro5_gt_one"]+=1;continue
        sc=Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(mol),isomericSmiles=True)
        if not sc:counts["no_ring_scaffold"]+=1;continue
        sim=float(DataStructs.TanimotoSimilarity(fpgen.GetFingerprint(mol),original_fps[cid]))
        if sim < .35 or sim >= .99999:
            counts["outside_lead_similarity_window"]+=1;continue
        if per_scaffold[sc]>=2:counts["scaffold_quota"]+=1;continue
        seen.add(canon);per_scaffold[sc]+=1
        clean.append({"generated_id":f"M2M_{cid}_{len(clean)+1:04d}","seed_chembl_id":cid,
            "seed_smiles":byid[cid],"canonical_smiles":canon,"Murcko_scaffold":sc,
            "Morgan_Tanimoto_to_own_seed":round(sim,6),"MW_Da":round(mw,3),
            "logP":round(lp,3),"HBD":hbd,"HBA":hba,"Ro5_violations":ro5,
            "GNINA_status":"NOT_DOCKED","BRAF_GNN_prediction":"NOT_INFERRED","ADMET_status":"NOT_COMPUTED"})
    table=pd.DataFrame(clean)
    if not len(table):raise RuntimeError("Actual model ran but no analogues survived documented filters")
    table.to_csv(OUT/"lead_seeded_analogue_candidates.csv",index=False)
    manifest={"status":"ACTUAL_REINVENT4_MOL2MOL_TWO_SELECTED_LEADS_GENERATION_ONLY",
        "upstream_git":commit,"prior":prior,"original_seed_ids":list(SEED_IDS),
        "seed_smiles_sha256":checksum(seeds),"original_20_screening_table_sha256":checksum(source),
        "model_output_sha256":checksum(sampled),"candidate_csv_sha256":checksum(OUT/"lead_seeded_analogue_candidates.csv"),
        "requested_per_seed":48,"seed":42,"raw_model_rows":len(output),
        "filtered_analogues":len(table),"distinct_scaffolds":table.Murcko_scaffold.nunique(),
        "by_seed":table.seed_chembl_id.value_counts().to_dict(),"exclusion_counts":dict(counts),
        "rules":"RDKit valid single SMILES, exclude strict BRAF 469/ChEMBL1200/previous REINVENT 74+58 and both seeds, Ro5 <=1, ring Murcko, 0.35<=Morgan ECFP4 Tanimoto to own seed<1, <=2 per scaffold.",
        "limitations":["These analogues ARE directly seeded from two chosen ChEMBL virtual-screening priorities.",
            "No new analogue has a measured BRAF V600E IC50, GNN/MLP/ADMET or GNINA yet.",
            "Only an exploratory single generation setting; similar SMILES not a validated inhibitor.",
            "Exclude comparisons are limited to known local project datasets, not global chemical literature."],
        "rdkit_version":rdBase.rdkitVersion}
    (OUT/"mol2mol_generation_manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps({"status":manifest["status"],"raw":len(output),"filtered":len(table),
                      "by_seed":manifest["by_seed"],"scaffolds":manifest["distinct_scaffolds"]},indent=2))
if __name__=="__main__":
    try:run()
    except BaseException as error:
        (OUT/"FAILURE_REPORT.json").write_text(json.dumps({"status":"MOL2MOL_NOT_COMPLETED",
             "error_type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()[-4500:]},indent=2,ensure_ascii=False))
        print("REINVENT4_MOL2MOL_FAILED",str(error),file=sys.stderr)
        sys.exit(1)

#!/usr/bin/env python3
"""Re-execute the project's genuine RF, GCN and ESOL MLP training on a fresh CPU runner.

Reuses the code cells in the committed Colab notebooks, rather than
implementing a different architecture. Reports version-dependent differences
truthfully; never overwrites the originally observed trained checkpoints.
"""
import json,os,subprocess,sys,traceback,random,copy,hashlib
from pathlib import Path
import numpy as np,pandas as pd
import torch,torch_geometric
from torch import nn
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from sklearn.preprocessing import StandardScaler
from rdkit import Chem, rdBase
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'experiment/results/fresh_model_training_replay'
OUT.mkdir(parents=True,exist_ok=True)

def read_cell(notebook,index):
    cells=json.loads((ROOT/notebook).read_text())['cells']
    if cells[index]['cell_type']!='code':raise RuntimeError('Expected a code cell')
    return ''.join(cells[index]['source'])

def metrics(truth,pred):
    return {'n':int(len(truth)),'mae':float(mean_absolute_error(truth,pred)),
      'rmse':float(np.sqrt(mean_squared_error(truth,pred))),
      'r2':float(r2_score(truth,pred))}

def run():
    original_rf=pd.read_csv(ROOT/'experiment/results/strict_v600e_rf/strict_v600e_scaffold_split_and_predictions.csv')
    original_gnn=json.loads((ROOT/'experiment/results/gnn_strict_v600e/gnn_metrics.json').read_text())
    original_mlp=json.loads((ROOT/'experiment/results/solubility_mlp/solubility_mlp_metrics.json').read_text())
    df=original_rf.copy().reset_index(drop=True)
    raw=ROOT/'experiment/source_codex37/v600e_assay_level_preliminary.csv'
    if len(df)!=469 or not raw.is_file():raise RuntimeError('Original 469 strict RF / assay source is missing')
    # Explicitly rerun original source rather than importing trained RF predictions.
    rf_dir=OUT/'RF_retrained'
    proc=subprocess.run([sys.executable,str(ROOT/'src/strict_v600e_rf_baseline.py'),'--input',str(raw),'--out',str(rf_dir)],capture_output=True,text=True,timeout=600)
    (OUT/'rf_stdout.log').write_text(proc.stdout);(OUT/'rf_stderr.log').write_text(proc.stderr)
    if proc.returncode:raise RuntimeError('RF re-training failed: '+proc.stderr[-1200:])
    newrf=pd.read_csv(rf_dir/'strict_v600e_scaffold_split_and_predictions.csv')
    if len(newrf)!=469 or set(newrf.smiles)!=set(df.smiles):raise RuntimeError('RF recreated compound IDs do not match source')
    aligned=newrf.set_index('smiles').loc[df.smiles]
    if not np.allclose(aligned.pIC50,df.pIC50,atol=1e-8) or not (aligned.split.to_numpy()==df.split.to_numpy()).all():
        raise RuntimeError('RF replay split/labels did not match original source')
    from sklearn.metrics import mean_absolute_error
    test_ref=df.loc[df.split=='test']
    test_rf=newrf.loc[newrf.split=='test']
    observed_rf=metrics(test_ref.pIC50.to_numpy(),test_ref.rf_prediction_pIC50.to_numpy())
    rereun_rf=metrics(test_ref.pIC50.to_numpy(),aligned.loc[test_ref.smiles,'rf_prediction_pIC50'].to_numpy())
    # GCN graph-building and 50-epoch model training from original notebook source (exact cells).
    import torch_geometric
    torch.set_num_threads(min(4,torch.get_num_threads()))
    random.seed(42);np.random.seed(42);torch.manual_seed(42)
    df['canonical_rdkit_smiles']=df.smiles
    scope={'df':df,'pd':pd,'np':np,'torch':torch,'torch_geometric':torch_geometric,
      'nn':nn,'mean_absolute_error':mean_absolute_error,'random':random,'copy':copy}
    exec(read_cell('colab/06_strict_gnn_vs_rf.ipynb',7),scope)
    exec(read_cell('colab/06_strict_gnn_vs_rf.ipynb',9),scope)
    pred=scope['predict_split']('test').sort_values('row_index')
    measured=df.loc[pred.row_index,'pIC50'].to_numpy(float)
    gnn_test=metrics(measured,pred.prediction_pIC50.to_numpy(float))
    # ESOL labels / descriptors / scaffold split from exact original archive;
    # its original training and prediction code is reused directly.
    esol=pd.read_csv(ROOT/'experiment/results/solubility_mlp/esol_scaffold_split_and_predictions.csv')
    if len(esol)!=1116:raise RuntimeError('Original ESOL 1116 QC rows missing')
    features=['MolWt','MolLogP','HBD','HBA','TPSA','RotBonds']
    if not set(features+['split','measured_logS']).issubset(esol):raise RuntimeError('ESOL features missing')
    random.seed(42);np.random.seed(42);torch.manual_seed(42)
    mlpscope={'esol':esol,'FEATURES':features,'SEED':42,'np':np,'pd':pd,'torch':torch,'nn':nn,
       'copy':copy,'StandardScaler':StandardScaler,'mean_absolute_error':mean_absolute_error}
    exec(read_cell('colab/07_esol_solubility_mlp.ipynb',9),mlpscope)
    mlp=mlpscope['model'];x=mlpscope['x'];mean=mlpscope['y_mean'];std=mlpscope['y_std'];idx=mlpscope['idx']
    mlp.eval()
    with torch.no_grad(): predicted=mlp(x[idx['test']]).numpy()*std+mean
    mlp_test=metrics(esol.measured_logS.to_numpy()[idx['test']],predicted)
    original={'rf':observed_rf,'gnn':original_gnn['metrics']['test'],
              'esol_mlp':original_mlp['metrics']['test']}
    reruns={'rf':rereun_rf,'gnn':gnn_test,'esol_mlp':mlp_test}
    differences={k:{'mae_absolute_delta':abs(v['mae']-original[k]['mae' if k!='rf' else 'mae'])} for k,v in reruns.items()}
    result={'status':'SUCCESS_FRESH_CPU_RF_GNN_MLP_RETRAINING',
      'original_model_test_metrics':original,'new_retraining_test_metrics':reruns,
      'absolute_differences':differences,'new_RNN_generation_not_included':True,
      'dataset_sizes':{'BRAF_structures':len(df),'ESOL_structures':len(esol),'BRAF_test':sum(df.split=='test'),'ESOL_test':sum(esol.split=='test')},
      'seed':42,'original_architecture_code':'Exact committed notebook cell7,cell9 from GNN06 and cell9 from MLP07 executed without parameter changes',
      'python':sys.version,'torch':torch.__version__,'torch_geometric':torch_geometric.__version__,
      'rdkit':rdBase.rdkitVersion,'warnings':[
         'Version/CPU backend may produce different parameters and metrics; a numerical difference is explicitly recorded.',
         'This is model training replay from original curated data, not an independent new biological validation.',
         'No ADMET-AI retraining, no full 20-compound GNINA docking rerun, and no Solar Pro4 report reproduction is claimed.',
         'Do not replace the originally archived user-run checkpoints with this replay.']}
    (OUT/'fresh_training_replay_manifest.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    pd.DataFrame([{'model':k,'original_test_MAE':original[k]['MAE'] if 'MAE' in original[k] else original[k]['mae'],
        'fresh_cpu_test_MAE':v['mae'],'abs_delta':abs((original[k]['MAE'] if 'MAE' in original[k] else original[k]['mae'])-v['mae'])} for k,v in reruns.items()]).to_csv(OUT/'training_replay_comparison.csv',index=False)
    print(json.dumps({'status':result['status'],'observed_MAE_differences':differences},indent=2))

if __name__=='__main__':
    try:run()
    except BaseException as e:
        result={'status':'FAILED_FRESH_MODEL_REPLAY','error':f'{type(e).__name__}: {e}','traceback':traceback.format_exc()[-3800:],
                'note':'Do not claim fresh model training success from this failure.'}
        (OUT/'FAILURE_REPORT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        print(result['error'],file=sys.stderr)
        sys.exit(1)
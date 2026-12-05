#!/usr/bin/env python3
"""Actual REINVENT4 pretrained Reinvent prior transfer-learning on STRICT train-only BRAF V600E SMILES.

Computational bonus study; not experimental target inhibition, and no held-out test
SMILES enter the TL training set. Requires official Zenodo pretrained checkpoint.
"""
import hashlib, json, os, subprocess, sys, shutil, time, traceback
from pathlib import Path
import pandas as pd, requests
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'experiment/results/reinvent4_tl_cpu'
OUT.mkdir(parents=True,exist_ok=True)
TAG='v4.8';SHA='80a8d21aefd9c0d3ec806377522effb30cfca12a'
URL='https://zenodo.org/records/20701824/files/reinvent_pubchem.prior?download=1'
EXPECTED_MD5='75052d5e93b2470e9c6684d369704f5f'
WORK=Path(os.getenv('RUNNER_TEMP','/tmp'))/'reinvent4_braf_tl'
SEED=42

def digest(p,typ='sha256'):
 h=hashlib.new(typ)
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def command(name,args,cwd=None,limit=900):
 print('RUN',name,flush=True)
 p=subprocess.run(args,capture_output=True,text=True,cwd=cwd,timeout=limit)
 (OUT/(name+'.stdout.log')).write_text(p.stdout)
 (OUT/(name+'.stderr.log')).write_text(p.stderr)
 if p.returncode: raise RuntimeError(name+' return '+str(p.returncode)+' '+p.stderr[-2500:])
 return p.stdout

def download_prior(target):
 with requests.get(URL,stream=True,timeout=(30,180)) as r:
  r.raise_for_status()
  if 'text/html' in r.headers.get('Content-Type','').lower():raise RuntimeError('HTML instead of checkpoint')
  count=0
  with target.open('wb') as f:
   for block in r.iter_content(1024*1024):
    if block:
     count+=len(block)
     if count>300*1024*1024:raise RuntimeError('Prior unexpectedly large')
     f.write(block)
 if count<1024*1024 or digest(target,'md5')!=EXPECTED_MD5:raise RuntimeError('Official Zenodo prior MD5/size mismatch')
 return count

def main():
 if WORK.exists():shutil.rmtree(WORK)
 WORK.mkdir(parents=True)
 source=ROOT/'experiment/results/strict_v600e_rf/strict_v600e_scaffold_split_and_predictions.csv'
 if not source.exists():raise FileNotFoundError('Restore original RF ZIP and scaffold labels first')
 data=pd.read_csv(source)
 if len(data)!=469 or data.smiles.duplicated().any() or set(data.split)!={'train','validation','test'}:raise RuntimeError('Unexpected curated strict BRAF dataset')
 train=data[(data.split=='train') & (data.pIC50>=7.0)].copy()
 validation=data[(data.split=='validation') & (data.pIC50>=7.0)].copy()
 if len(train)<100 or len(validation)<5:raise RuntimeError('Too few independent train/validation molecules')
 train_smi=OUT/'tl_train_BRAF_V600E_pIC50_ge7.smi'
 valid_smi=OUT/'tl_validation_BRAF_V600E_pIC50_ge7.smi'
 train_smi.write_text('\n'.join(train.smiles)+'\n')
 valid_smi.write_text('\n'.join(validation.smiles)+'\n')
 assert not(set(train.smiles)&set(validation.smiles))
 assert not(set(train.smiles)&set(data.loc[data.split=='test','smiles']))
 repo=WORK/'REINVENT4'
 command('git_clone',['git','clone','--depth','1','--branch',TAG,'https://github.com/MolecularAI/REINVENT4.git',str(repo)],limit=180)
 actual=command('git_rev',['git','rev-parse','HEAD'],cwd=repo).strip()
 if actual!=SHA:raise RuntimeError('Upstream version changed, refuse')
 command('install_cpu',[sys.executable,'install.py','cpu','-d','none'],cwd=repo,limit=1800)
 command('cli_help',['reinvent','--help'],cwd=repo,limit=100)
 model=WORK/'reinvent_pubchem.prior';size=download_prior(model)
 agent=OUT/'BRAF_train_adapted_agent.model'
 tl=WORK/'transfer_learning.toml'
 tl.write_text('run_type = "transfer_learning"\n'+'device = "cpu"\n'+f'tb_logdir = "{WORK}/tensorboard_tl"\n'+
   '[parameters]\n'+f'input_model_file = "{model}"\n'+f'smiles_file = "{train_smi}"\n'+
   f'validation_smiles_file = "{valid_smi}"\n'+f'output_model_file = "{agent}"\n'+
   'num_epochs = 2\nsave_every_n_epochs = 2\nbatch_size = 32\nnum_refs = 0\nsample_batch_size = 100\ntb_isim = false\n')
 shutil.copy2(tl,OUT/'actual_tl_config.toml')
 command('real_transfer_learning',['reinvent',str(tl),'-l',str(OUT/'transfer_learning.log'),'-s',str(SEED)],cwd=repo,limit=1100)
 if not agent.is_file() or agent.stat().st_size<100000:raise RuntimeError('REINVENT TL did not produce valid real agent checkpoint')
 sample=OUT/'sampled_from_BRAF_TL_agent.csv'
 sample_cfg=WORK/'sample_adapted.toml'
 sample_cfg.write_text('run_type = "sampling"\ndevice = "cpu"\n[parameters]\n'+f'model_file = "{agent}"\n'+
        f'output_file = "{sample}"\nnum_smiles = 80\nunique_molecules = true\nrandomize_smiles = false\n')
 shutil.copy2(sample_cfg,OUT/'actual_tl_sampling_config.toml')
 command('real_adapted_sampling',['reinvent',str(sample_cfg),'-l',str(OUT/'tl_sampling.log'),'-s',str(SEED)],cwd=repo,limit=750)
 if not sample.is_file() or sample.stat().st_size<100:raise RuntimeError('TL agent did not produce sampled SMILES')
 info={'checkpoint_verified':True,'model_family':'REINVENT4_Reinvent_RNN','mode':'BRAF_train_split_transfer_learning',
       'upstream_git_sha':SHA,'prior_sha256':digest(model),'checkpoint_url':URL,'checkpoint_md5':digest(model,'md5'),
       'adapted_agent_sha256':digest(agent),'adapted_agent_bytes':agent.stat().st_size,
       'seed':SEED,'transfer_learning_details':{'epoch_count':2,'batch_size':32,'train_molecule_count':len(train),
       'validation_molecule_count':len(validation),'holdout_test_count_excluded':sum(data.split=='test'),
       'pIC50_train_min':7.0,'train_file_sha256':digest(train_smi),'validation_file_sha256':digest(valid_smi),
       'no_test_smiles_used_in_training':True},
       'note':'TL of PubChem prior on strict BRAF V600E train split high-pIC50 measured compounds, no RL and no generated molecule efficacy proof'}
 meta=OUT/'prior_and_tl_provenance.json';meta.write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
 command('rdkit_generated_qc',[sys.executable,str(ROOT/'src/reinvent4_postprocess.py'),'--root',str(ROOT),
    '--raw',str(sample),'--metadata',str(meta),'--outdir',str(OUT)],limit=360)
 print('GENUINE_REINVENT4_BRAF_TL_AND_SAMPLE_QC_COMPLETED',flush=True)

if __name__=='__main__':
 try:main()
 except BaseException as e:
  (OUT/'FAILURE_REPORT.json').write_text(json.dumps({'status':'NOT_COMPLETE_BRAF_TL_SAMPLING','error':f'{type(e).__name__}: {e}',
       'traceback':traceback.format_exc()[-3200:],'caveat':'No invented generated molecules. Prior sampling alone does not prove BRAF potency.'},indent=2,ensure_ascii=False)+'\n')
  print('REINVENT4_BRAF_TL_FAILED',str(e),file=sys.stderr);sys.exit(1)
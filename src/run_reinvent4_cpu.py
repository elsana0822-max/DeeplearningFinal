#!/usr/bin/env python3
"""Run real, official REINVENT4 RNN prior sampling on a HOSTED runner.

No Docker/local GPU; logs truthful failure. Only real generated SMILES are
passed to RDKit QC. Never generate fake or scripted replacement molecules.
"""
import json, hashlib, os, shutil, subprocess, sys, time, urllib.parse
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'experiment/results/reinvent4_cpu'
OUT.mkdir(parents=True,exist_ok=True)
WORK=Path(os.getenv('RUNNER_TEMP','/tmp'))/'reinvent4_braf_cpu'
UPSTREAM_TAG='v4.8'
UPSTREAM_SHA='80a8d21aefd9c0d3ec806377522effb30cfca12a'
PRIOR_URL='https://zenodo.org/records/20701824/files/reinvent_pubchem.prior?download=1'
PRIOR_MD5='75052d5e93b2470e9c6684d369704f5f'
MAX_DOWNLOAD_BYTES=300*1024*1024
N=96
SEED=42

def file_digest(p,alg='sha256'):
    h=hashlib.new(alg)
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def run_step(label,cmd,cwd=None,timeout=300,env=None):
    start=time.time()
    r=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,timeout=timeout,env=env)
    with (OUT/(label+'.stdout.log')).open('w') as f:f.write(r.stdout)
    with (OUT/(label+'.stderr.log')).open('w') as f:f.write(r.stderr)
    if r.returncode:
        raise RuntimeError(f'{label} returned {r.returncode}; {r.stderr[-3500:]}')
    print(f'{label}: success ({round(time.time()-start)}s)',flush=True)
    return r

def main():
    if WORK.exists(): shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    source=WORK/'REINVENT4'
    run_step('git_clone', ['git','clone','--depth','1','--branch',UPSTREAM_TAG,'https://github.com/MolecularAI/REINVENT4.git',str(source)],timeout=180)
    actual=run_step('git_revision',['git','rev-parse','HEAD'],cwd=source).stdout.strip()
    if actual!=UPSTREAM_SHA:raise RuntimeError(f'Expected REINVENT4 {UPSTREAM_SHA}, got {actual}')
    # Requires upstream v4.8 deps, including torch CPU. Installed ONLY on GitHub runner.
    run_step('install_cpu',['python','install.py','cpu','-d','none'],cwd=source,timeout=1800)
    run_step('cli_help',['reinvent','--help'],cwd=source,timeout=120)
    model=WORK/'reinvent_pubchem.prior'
    response=requests.get(PRIOR_URL,stream=True,timeout=(30,180),allow_redirects=True)
    response.raise_for_status()
    if 'text/html' in response.headers.get('content-type','').lower():raise RuntimeError('Zenodo URL returned an HTML page, not model weights')
    count=0
    with model.open('wb') as f:
        for block in response.iter_content(chunk_size=1024*1024):
            if block:
                count+=len(block)
                if count>MAX_DOWNLOAD_BYTES:raise RuntimeError('Prior file too large for bounded CPU feasibility trial')
                f.write(block)
    if count<1024*1024:raise RuntimeError(f'Prior too small: {count} bytes')
    md5=file_digest(model,'md5')
    if md5!=PRIOR_MD5:raise RuntimeError(f'Official prior MD5 mismatch: got {md5} expected {PRIOR_MD5}')
    info={'checkpoint_verified':True,'model_family':'REINVENT4_Reinvent_RNN',
          'upstream_git_sha':actual,'upstream_release_tag':UPSTREAM_TAG,
          'checkpoint_url':PRIOR_URL,'checkpoint_md5':md5,'checkpoint_sha256':file_digest(model),
          'checkpoint_bytes':count,'seed':SEED,'requested_samples':N,
          'mode':'sampling_no_training_no_reinforcement','device':'cpu',
          'model_license':'Review upstream Zenodo source metadata / Apache-2.0',
          'note':'Only prior sampling. No target-specific tuning or claimed BRAF inhibitory molecules.'}
    meta=OUT/'prior_provenance.json';meta.write_text(json.dumps(info,indent=2))
    csv=OUT/'raw_reinvent4_samples.csv'
    config=WORK/'sampling.toml'
    config.write_text('run_type = "sampling"\n'+'device = "cpu"\n'+'[parameters]\n'+
        f'model_file = "{model}"\n'+f'output_file = "{csv}"\n'+
        f'num_smiles = {N}\n'+'unique_molecules = true\n'+'randomize_smiles = false\n')
    shutil.copy2(config,OUT/'actual_sampling_config.toml')
    run_step('real_reinvent_sampling',['reinvent',str(config),'-l',str(OUT/'sampling.log'),'-s',str(SEED)],cwd=source,timeout=900)
    if not csv.is_file() or csv.stat().st_size<25:raise RuntimeError('REINVENT4 returned no real sample CSV')
    run_step('rdkit_postprocess',[sys.executable,str(ROOT/'src/reinvent4_postprocess.py'),'--root',str(ROOT),'--raw',str(csv),'--metadata',str(meta),'--outdir',str(OUT)],timeout=400)
    print('OFFICIAL_REINVENT4_SAMPLING_AND_QC_SUCCESS',flush=True)

if __name__=='__main__':
    try:main()
    except BaseException as e:
        import traceback
        details={'status':'NO_REINVENT4_GENERATION_CLAIM','error_type':type(e).__name__,
                 'error_message':str(e),'traceback':traceback.format_exc()[-3500:],
                 'official_upstream_release':UPSTREAM_TAG,'official_prior':PRIOR_URL,
                 'note':'Real RNN sampling failed or could not be verified. No molecules were invented to fill the result.'}
        (OUT/'FAILURE_REPORT.json').write_text(json.dumps(details,ensure_ascii=False,indent=2)+'\n')
        print('REINVENT4_NOT_COMPLETED:',str(e),file=sys.stderr)
        sys.exit(1)
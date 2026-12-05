from pathlib import Path
import json,sys,textwrap,ast,hashlib
ROOT=Path(__file__).resolve().parents[1]
PIN=sys.argv[1] if len(sys.argv)>1 else '975d5c3c7401fc507c2b5fae72ec3bf6cb8387eb'
EMBEDDED_PATHS=['src/run_mol2mol_gnina.py','experiment/plans/mol2mol_gnina_22/input_compounds.csv','experiment/plans/mol2mol_gnina_22/input_manifest.json']
EMBEDDED={p:{'text':(ROOT/p).read_bytes().decode('utf-8'),'sha256':hashlib.sha256((ROOT/p).read_bytes()).hexdigest()} for p in EMBEDDED_PATHS}
BOOTSTRAP='''
# 전달된 노트북에 포함된 새 실행 코드와 입력을 검증하여 배치합니다.
# 공개 GitHub에는 저장된 기존 데이터의 고정 버전만 요청합니다.
EMBEDDED_FILES=json.loads('''+repr(json.dumps(EMBEDDED,ensure_ascii=False))+''')
EMBEDDED_FILE_SHA256={}
for relative_path,record in EMBEDDED_FILES.items():
    target=REPO/relative_path
    if not target.resolve().is_relative_to(REPO.resolve()):
        raise RuntimeError('포함 파일의 경로가 저장소 밖을 가리킵니다.')
    payload=record['text'].encode('utf-8')
    if hashlib.sha256(payload).hexdigest()!=record['sha256']:
        raise RuntimeError('노트북에 포함된 파일 해시 불일치: '+relative_path)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(payload)
    EMBEDDED_FILE_SHA256[relative_path]=record['sha256']
print('포함된 새 실행 코드·입력 3개 해시 확인 완료.')
'''
cells=[]
def md(s):cells.append({'cell_type':'markdown','metadata':{},'source':textwrap.dedent(s).strip()+'\n'})
def code(s):
 s=textwrap.dedent(s).strip()+'\n';ast.parse(s)
 cells.append({'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':s})
md('''
# 12. Mol2Mol 새 유사체 GNINA 도킹
**새 유사체 20개 + 출발 구조 2개 대조 = 총 22개 입력.** 기존 ChEMBL 20개 도킹 결과는 그대로 보존합니다.

- 상단 **런타임 → 런타임 유형 변경 → GPU**를 선택하고 아래 셀을 위에서부터 실행하세요.
- 처음에는 파일 업로드가 필요 없습니다. 중단 후 재개할 때만 아래 `RESUME_FROM_ZIP=True`로 바꾸고 가장 최근에 내려받은 **이번 Mol2Mol 중간 ZIP**을 올리세요.
- 이 노트북 자체에 새 실행 코드·고정 입력이 포함되어 있습니다. GitHub에서 검증된 기존 실험 데이터를 고정 버전으로 가져오고, 포함된 새 실행 코드·입력의 해시를 검사합니다.
- 먼저 대조 2개와 유사체 1개를 시험하고, 나머지는 5개씩 실행하여 중간 ZIP을 내려받습니다.
- 사전 CPU 3D 준비에서 `M2M_CHEMBL7312_0011`은 지정된 입체구조의 좌표 생성에 실패했습니다. 해당 행을 실패로 기록하고 나머지는 계속 진행하도록 만들었습니다. 22개 모두의 성공을 가정하지 않습니다.
- 이 노트북은 코드·입력·CPU 준비를 점검한 실행용 파일입니다. **이 노트북으로 새 GNINA GPU 실행이 성공했는지는 실제 실행 결과로 확인합니다.**
''')
code('''
# 1. GPU와 실행 환경 확인, 고정된 코드·입력 가져오기
RESUME_FROM_ZIP = False # @param {type:"boolean"}
import os, sys, json, csv, hashlib, shutil, subprocess, signal, time, re, site, zipfile
from pathlib import Path
from datetime import datetime, timezone
from google.colab import files
SOURCE_COMMIT = "''' + PIN + '''"
REPO = Path('/content/DeeplearningFinal_Mol2Mol_GNINA')
OUT = Path('/content/BRAF_Mol2Mol_GNINA_22')
BIN_DIR = Path('/content/GNINA_binary')
BIN_DIR.mkdir(parents=True, exist_ok=True)
if shutil.which('nvidia-smi') is None:
    raise RuntimeError('GPU 런타임을 선택한 뒤 이 셀부터 다시 실행하세요. GNINA 파일은 아직 내려받지 않았습니다.')
gpu = subprocess.run(['nvidia-smi','--query-gpu=name,driver_version','--format=csv,noheader'],capture_output=True,text=True)
if gpu.returncode != 0 or not gpu.stdout.strip():
    raise RuntimeError('현재 GPU가 배정되지 않았습니다. GPU 런타임을 확인하세요.')
print('GPU:',gpu.stdout.strip())
subprocess.run([sys.executable,'-m','pip','install','-q','rdkit==2026.9.3','requests'],check=True)
if not (REPO/'.git').exists():
    subprocess.run(['git','clone','--depth','1','https://github.com/elsana0822-max/DeeplearningFinal.git',str(REPO)],check=True)
subprocess.run(['git','-C',str(REPO),'fetch','--depth','1','origin',SOURCE_COMMIT],check=True)
subprocess.run(['git','-C',str(REPO),'checkout','--detach',SOURCE_COMMIT],check=True)
actual_commit=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip()
if actual_commit != SOURCE_COMMIT:
    raise RuntimeError('고정한 실험 코드 버전과 일치하지 않습니다.')
from rdkit import rdBase
if rdBase.rdkitVersion != '2026.09.3':
    raise RuntimeError('RDKit 버전이 맞지 않습니다. 런타임을 새로 시작한 후 다시 실행하세요.')
''' + BOOTSTRAP + '''
PLAN=json.loads((REPO/'experiment/plans/mol2mol_gnina_22/input_manifest.json').read_text())
RUNNER=REPO/'src/run_mol2mol_gnina.py'
RESUME_ZIP=None
if RESUME_FROM_ZIP:
    print('가장 최근의 Mol2Mol_GNINA_22 중간/결과 ZIP 한 개를 선택하세요.')
    uploaded=files.upload()
    names=[n for n in uploaded if n.lower().endswith('.zip')]
    if len(names)!=1:
        raise RuntimeError('이번 Mol2Mol 결과 ZIP 한 개만 선택해야 합니다.')
    RESUME_ZIP=Path(names[0]).resolve()
    print('재개 파일:',RESUME_ZIP.name)
print('고정 입력: 유사체20 + 출발 구조 대조2. 소스 버전:',SOURCE_COMMIT[:12])
''')
md('''
## 2. 공식 GNINA 준비
약 **2.06GB**를 Colab 서버에 다운로드합니다. 이 파일은 결과 ZIP에 넣지 않습니다. 이전에 내려받은 파일은 해시가 같을 때 재사용합니다. 누락된 CUDA12 라이브러리가 확인되는 경우에만 필요한 패키지를 설치하고 그 내역을 기록합니다.
''')
code(r'''
import requests
from tqdm.auto import tqdm
GNINA=BIN_DIR/'gnina'
EXPECTED_SHA=PLAN['gnina']['sha256']
EXPECTED_BYTES=PLAN['gnina']['size_bytes']
def sha_file(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as fp:
        for block in iter(lambda:fp.read(4*1024*1024),b''): h.update(block)
    return h.hexdigest()
cache_ok=GNINA.exists() and GNINA.stat().st_size==EXPECTED_BYTES and sha_file(GNINA)==EXPECTED_SHA
if not cache_ok:
    if shutil.disk_usage('/content').free < 5_000_000_000:
        raise RuntimeError('Colab 서버의 여유 디스크 공간이 부족합니다.')
    temp=BIN_DIR/'gnina.download'
    with requests.get(PLAN['gnina']['url'],stream=True,timeout=(30,180)) as response:
        response.raise_for_status()
        with temp.open('wb') as fp, tqdm(total=EXPECTED_BYTES,unit='B',unit_scale=True,desc='GNINA') as bar:
            for block in response.iter_content(chunk_size=4*1024*1024):
                if block: fp.write(block);bar.update(len(block))
    if temp.stat().st_size!=EXPECTED_BYTES or sha_file(temp)!=EXPECTED_SHA:
        raise RuntimeError('GNINA 다운로드 크기/해시가 일치하지 않습니다. 이 셀을 다시 실행하세요.')
    temp.replace(GNINA)
GNINA.chmod(0o755)
lib_to_wheel={
 'libcudart.so.12':'nvidia-cuda-runtime-cu12','libcudnn.so.9':'nvidia-cudnn-cu12',
 'libcublas.so.12':'nvidia-cublas-cu12','libcublasLt.so.12':'nvidia-cublas-cu12',
 'libcufft.so.11':'nvidia-cufft-cu12','libcusparse.so.12':'nvidia-cusparse-cu12',
 'libcusolver.so.11':'nvidia-cusolver-cu12','libnvJitLink.so.12':'nvidia-nvjitlink-cu12'}
def loader_paths():
    found=[]
    for package_site in site.getsitepackages():
        for candidate in (Path(package_site)/'nvidia').glob('*/lib'):
            if any(candidate.glob('*.so.12*')) or any(candidate.glob('libcudnn.so.9*')) or any(candidate.glob('libcufft.so.11*')) or any(candidate.glob('libcusolver.so.11*')):
                found.append(str(candidate))
    return sorted(set(found))
original_loader=os.environ.get('LD_LIBRARY_PATH','')
def refresh_loader():
    os.environ['LD_LIBRARY_PATH']=':'.join(loader_paths()+([original_loader] if original_loader else []))
def missing_libraries():
    p=subprocess.run(['ldd',str(GNINA)],capture_output=True,text=True,env=os.environ.copy())
    return sorted(set(re.findall(r'(\S+)\s+=>\s+not found',p.stdout+'\n'+p.stderr)))
installed=[]
for _ in range(4):
    refresh_loader();missing=missing_libraries()
    print('누락된 공유 라이브러리:',missing or '없음')
    if not missing:break
    unknown=[n for n in missing if n not in lib_to_wheel]
    if unknown:raise RuntimeError('자동 설치 대상으로 확인하지 않은 의존성: '+str(unknown))
    packages=sorted({lib_to_wheel[n] for n in missing}-set(installed))
    if not packages:raise RuntimeError('의존성 설치 후에도 라이브러리를 찾지 못했습니다: '+str(missing))
    if shutil.disk_usage('/content').free<3_000_000_000:raise RuntimeError('CUDA 패키지를 설치할 디스크 공간이 부족합니다.')
    subprocess.run([sys.executable,'-m','pip','install','-q','--no-cache-dir',*packages],check=True)
    installed.extend(packages)
refresh_loader()
if missing_libraries():raise RuntimeError('GNINA 의존성 누락: '+str(missing_libraries()))
version=subprocess.run([str(GNINA),'--version'],capture_output=True,text=True,timeout=120,env=os.environ.copy())
version_text=(version.stdout+'\n'+version.stderr).strip()
SETUP={
 'recorded_utc':datetime.now(timezone.utc).isoformat(),'existing_data_commit':SOURCE_COMMIT,
 'embedded_file_sha256':EMBEDDED_FILE_SHA256,
 'gpu':gpu.stdout.strip(),'python':sys.version,'rdkit':rdBase.rdkitVersion,
 'gnina_sha256':EXPECTED_SHA,'gnina_version':version_text,'gnina_version_returncode':version.returncode,
 'installed_cuda12_wheels':installed,'cuda_loader_paths':loader_paths()}
SETUP_PATH=BIN_DIR/('runtime_setup_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.json')
SETUP_PATH.write_text(json.dumps(SETUP,ensure_ascii=False,indent=2)+'\n')
print(version_text)
if version.returncode!=0 or 'v1.3.3' not in version_text:
    raise RuntimeError('GNINA 실행 환경 확인에 실패했습니다. 위 출력과 설치 기록을 확인하세요.')
print('공식 GNINA 해시·의존성·버전 확인 완료. 아직 유사체 도킹 결과를 생성한 것은 아닙니다.')
''')
md('''
## 3. 시험 실행 — 출발 구조 2개 + 첫 유사체 1개
완료된 분자는 재개 시 건너뜁니다. 처음 실행에서는 대조 2개가 실제로 성공한 경우에만 다음 단계로 진행합니다. 아래에 표시되는 분자 ID와 진행 단계를 확인하세요. 점수는 실행 후 생성됩니다.
''')
code('''
def manifest():
    p=OUT/'run_manifest.json'
    return json.loads(p.read_text()) if p.exists() else None

def download_checkpoint(final=False):
    p=OUT/'latest_checkpoint.zip'
    if not p.exists():return
    m=manifest() or {};c=m.get('counts',{})
    name='Mol2Mol_GNINA_22_Result.zip' if final else f"Mol2Mol_GNINA_22_Checkpoint_{c.get('attempted',0):02d}.zip"
    dest=Path('/content')/name
    shutil.copy2(p,dest)
    print('보관할 결과 ZIP:',name,'|',c)
    try:files.download(str(dest))
    except Exception as exc:print('자동 다운로드가 시작되지 않았습니다. Colab 파일 패널에서 직접 다운로드하세요:',dest,exc)

def run_batch(max_new):
    global RESUME_ZIP
    cmd=[sys.executable,'-u',str(RUNNER),'--repo-root',str(REPO),'--out',str(OUT),
         '--gnina-bin',str(GNINA),'--max-new',str(max_new),'--runtime-setup',str(SETUP_PATH)]
    if RESUME_ZIP is not None:cmd.extend(['--resume-zip',str(RESUME_ZIP)])
    print('이번 묶음에서 새로 시도할 입력 최대',max_new,'개. 분자별 결과를 저장합니다.',flush=True)
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1,env=os.environ.copy())
    try:
        for line in proc.stdout:print(line,end='',flush=True)
        rc=proc.wait()
    except KeyboardInterrupt:
        proc.send_signal(signal.SIGINT)
        try:proc.wait(timeout=45)
        except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=10)
        download_checkpoint()
        raise
    finally:
        # 복원 이후 중단했어도 같은 실행의 새 로컬 checkpoint에서 이어갑니다.
        # ZIP 복원 자체가 실패했거나 서로 다른 실행이면 업로드 경로를 유지합니다.
        if RESUME_ZIP is not None and (OUT/'checkpoint.json').exists():
            try:
                with zipfile.ZipFile(RESUME_ZIP) as archive:
                    restored_origin=json.loads(archive.read('checkpoint.json'))
                current_state=json.loads((OUT/'checkpoint.json').read_text())
                lineage_keys=('created_utc','protocol_sha256')
                if all(current_state.get(k) and current_state.get(k)==restored_origin.get(k) for k in lineage_keys):
                    RESUME_ZIP=None
            except (OSError,ValueError,KeyError,zipfile.BadZipFile):
                pass
    if rc!=0:
        download_checkpoint()
        raise RuntimeError('실행이 중단됐습니다. 위 오류와 내려받은 중간 ZIP을 이 대화에 보내주세요. exit='+str(rc))
    RESUME_ZIP=None
    download_checkpoint()
    return manifest()

pilot=run_batch(3)
with (OUT/'candidate_results.csv').open(encoding='utf-8-sig',newline='') as fp:
    control_rows=[r for r in csv.DictReader(fp) if r['role']=='SEED_CONTROL']
if len(control_rows)!=2 or any(r['status']!='DOCK_SUCCESS' for r in control_rows):
    raise RuntimeError('출발 구조 대조 2개의 도킹이 모두 성공하지 않았습니다. 다음 셀 대신 중간 ZIP과 오류 출력을 이 대화에 보내주세요.')
print('대조 2개 도킹 성공. 아래 셀에서 나머지 입력을 진행할 수 있습니다.')
''')
md('''
## 4. 나머지 입력 실행 — 5개씩 중간 ZIP 보관
브라우저가 여러 파일 다운로드를 막으면 허용하세요. Colab 런타임이 종료되면 서버 내부 파일은 사라질 수 있으므로 **내려받은 중간 ZIP을 PC에 보관**해야 합니다.

사전 준비 실패가 확인된 0011은 실패로 남기고 나머지 입력은 계속합니다. 실패한 구조의 입체표기를 임의로 수정하지 않습니다. 이전에 성공한 입력은 다시 계산하지 않습니다.
''')
code('''
with (OUT/'candidate_results.csv').open(encoding='utf-8-sig',newline='') as fp:
    controls=[r for r in csv.DictReader(fp) if r['role']=='SEED_CONTROL']
if len(controls)!=2 or any(r['status']!='DOCK_SUCCESS' for r in controls):
    raise RuntimeError('먼저 위의 시험 실행에서 출발 구조 대조 2개가 성공했는지 확인하세요.')
for batch_number in range(1,7):
    before=manifest()
    if before['counts']['not_run']==0:break
    remaining=before['counts']['not_run']
    print('추가 묶음',batch_number,'| 남은 입력',remaining)
    after=run_batch(5)
    if after['counts']['not_run']>=remaining:
        raise RuntimeError('남은 입력 수가 줄지 않았습니다. 결과 ZIP과 로그를 확인하세요.')
finished=manifest()
print(json.dumps(finished['counts'],ensure_ascii=False,indent=2))
print('현재 실행 상태:',finished['status'])
if finished['counts']['not_run']:
    print('아직 미시도 입력이 남아 있습니다. 최신 중간 ZIP을 보관하고 이 셀을 다시 실행할 수 있습니다.')
else:
    print('모든 입력의 시도 결과가 기록됐습니다. 성공과 준비/도킹 실패를 구분하여 최종 ZIP을 보관하세요.')
download_checkpoint(final=finished['counts']['not_run']==0)
''')
md('''
## 5. 결과 ZIP 다시 다운로드
**`Mol2Mol_GNINA_22_Result.zip`을 이 대화에 업로드하세요.** 도킹 SDF·분자별 로그·실제 점수·실패·새 실행의 출발 구조 대비 비교가 들어 있습니다. 최종 입력22개가 모두 성공하거나 포즈가110개라고 미리 가정하지 않습니다.

원래 GNN·MLP·ADMET 결과와 통합하고 실제 성공 범위를 확인한 후 보고서 근거를 업데이트합니다. 새 결과가 확인되기 전에는 기존 문서의 ‘유사체 GNINA 미실시’를 성공으로 바꾸지 않습니다.
''')
code('''
if not (OUT/'latest_checkpoint.zip').exists():
    raise RuntimeError('아직 결과 ZIP이 없습니다. 위 셀의 실행 상태를 확인하세요.')
m=manifest()
print('상태:',m['status'])
print('성공/실패/미시도:',m['counts'])
download_checkpoint(final=m['counts']['not_run']==0)
''')
nb={'cells':cells,'metadata':{'accelerator':'GPU','colab':{'name':'12_mol2mol_20_analogues_gnina.ipynb','provenance':[]},'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}},'nbformat':4,'nbformat_minor':5}
for i,c in enumerate(nb['cells']):c['id']=f'm2m-gnina-{i:02d}'
out=ROOT/'colab/12_mol2mol_20_analogues_gnina.ipynb'
out.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')
print(json.dumps({'file':str(out),'code_cells':sum(c['cell_type']=='code' for c in cells),'source_commit':PIN},ensure_ascii=False))

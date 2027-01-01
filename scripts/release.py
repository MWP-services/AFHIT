"""Maak een zelfstandige publieke ZIP uit de gecontroleerde bronnen."""
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',required=True,type=Path)
parser.add_argument('--origin',default='',help='Alleen het bevestigde definitieve HTTPS-domein.')
args=parser.parse_args()
output=args.output.resolve()
output.parent.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='afhit-release-') as tmp:
    stage=Path(tmp)/'Arjan-Honkoop-Website-Azure'
    stage.mkdir()
    for folder in ['dist','content','scripts','.github']:
        shutil.copytree(ROOT/folder,stage/folder,ignore=shutil.ignore_patterns('_qa*','__pycache__','*.pyc'))
    for name in ['README.md','OPLEVERNOTITIES.md','CONTROLE.md','PRIVACY-BEHEER.md','LIVE-ZETTEN.md','.gitignore']:
        shutil.copy2(ROOT/name,stage/name)
    if args.origin:
        path=stage/'content/afhit-sitegegevens.json'
        info=json.loads(path.read_text());info['publieke_url']=args.origin.rstrip('/')
        path.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    subprocess.run([sys.executable,str(stage/'scripts/render-site.py'),'--public'],check=True,cwd=stage)
    subprocess.run([sys.executable,str(stage/'scripts/audit.py'),'--mode','public'],check=True,cwd=stage)
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(stage.rglob('*')):
            if path.is_file(): archive.write(path,path.relative_to(stage.parent))
with zipfile.ZipFile(output) as archive:
    if archive.testzip(): raise SystemExit('ZIP-controle mislukt')
    count=len(archive.namelist())
print(f'Gereed: {output} ({count} bestanden, {output.stat().st_size:,} bytes).')

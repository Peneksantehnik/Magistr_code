"""Exercise the actual Python files, I/O fixtures and downloads in a temporary directory."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
from zipfile import ZipFile

root = Path('dist/practice')
index = {x['id']:x for x in json.loads((root/'index.json').read_text())}
total = cases = packages = 0
with tempfile.TemporaryDirectory() as work:
    for source in sorted(Path('practice/python').glob('*.json')):
        bank = json.loads(source.read_text())
        folder = root/'python'/source.stem
        for group in ('ordinary','strong'):
            rows = [t for t in bank['tasks'] if (t['level']==4)==(group=='strong')]
            text = (folder/(group+'.md')).read_text()
            with ZipFile(folder/(group+'.zip')) as z:
                assert z.namelist()==[t['id']+'.py' for t in rows] and not z.testzip()
                packages += 1
                for t in rows:
                    k = t['id']
                    row = index[k]
                    assert row['group']==group and row['statement']==t['statement']
                    script = (folder/(k+'.py')).resolve()
                    assert script.read_bytes()==z.read(k+'.py')==t['solution'].encode()
                    doc = (folder/(k+'.md')).read_text()
                    assert doc[doc.index('### '):] in text and t['solution'].strip() not in doc
                    if t['mode']!='console':
                        continue
                    assert row['expected']==t['cases'][0]['output']
                    for c in t['cases']:
                        p = subprocess.run([sys.executable,'-I',script],cwd=work,input=c['input']+'\n',
                                           text=True,capture_output=True,timeout=4)
                        assert p.returncode==0 and p.stdout.rstrip('\n')==c['output'],(k,c,p.stdout,p.stderr)
                        cases += 1
                    total += 1
print(total,'console programs,',cases,'input/output checks,',packages,'pairs of MD and ZIP files')

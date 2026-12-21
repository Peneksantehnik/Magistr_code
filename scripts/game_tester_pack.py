from zipfile import ZipFile
from io import BytesIO
from pathlib import PurePosixPath
import re
M={25:('gamelab.zip',),26:('gate-test-draft.docx','gate-test-example.docx'),27:('night-station-starter.pptx','night-station-example.pptx','night-station-reveal.html'),28:('courier-passport-starter.docx','courier-passport-example.docx')}
LAB={'GameLab/index.txt','GameLab/Docs/brief.txt','GameLab/Art/map.txt','GameLab/Builds/build-01.txt'}
def validate_asset(name,data,check_text):
 if name.endswith('.html'):
  check_text(name,data)
  text=data.decode('utf-8')
  assert not re.search(r'https?:|\b(?:fetch|eval|XMLHttpRequest)\b|\b(?:src|href)\s*=',text,re.I)
  assert text.count('<li hidden>')==3
  return
 with ZipFile(BytesIO(data)) as z:
  assert not z.testzip()
  if name=='gamelab.zip':
   assert set(z.namelist())==LAB
   for f in LAB:check_text(f,z.read(f))
   assert {'GameLab/'+f for f in z.read('GameLab/index.txt').decode().splitlines()[1:]}==LAB-{'GameLab/index.txt'}
   return
  names=z.namelist()
  for f in names:
   assert not re.search(r'vba|externalLink|embeddings|ActiveX',f,re.I)
   assert not PurePosixPath(f).is_absolute() and '..' not in PurePosixPath(f).parts
   if f.endswith('.rels'):assert not re.search(br'TargetMode="External"',z.read(f))
  assert '[Content_Types].xml' in names
  if name.endswith('.docx'):
   assert 'word/document.xml' in names
  else:
   assert sum(bool(re.fullmatch(r'ppt/slides/slide[0-9]+\.xml',f)) for f in names)==4
def validate_archive(n,z,check_text):
 names={'README.md','Как открыть.txt',*('solution/'+f for f in M[n])}
 if n==25:names.update('solution/'+f for f in LAB)
 assert set(z.namelist())==names
 for f in M[n]:validate_asset(f,z.read('solution/'+f),check_text)
 if n==25:
  with ZipFile(BytesIO(z.read('solution/gamelab.zip'))) as inner:
   for f in LAB:assert z.read('solution/'+f)==inner.read(f)
 check_text('README.md',z.read('README.md'))
 check_text('Как открыть.txt',z.read('Как открыть.txt'))

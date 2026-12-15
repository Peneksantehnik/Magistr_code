from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from zipfile import ZipFile,ZIP_DEFLATED
with TemporaryDirectory() as tmp:
    root=Path(tmp);names=['plan.txt','draft.txt']
    for n in names:(root/n).write_text(n)
    with ZipFile(root/'backup.zip','w',ZIP_DEFLATED) as z:
        for n in names:z.write(root/n,n)
    with ZipFile(root/'backup.zip') as z:
        assert not z.testzip() and sorted(z.namelist())==sorted(names)
        for n in names:assert sha256(z.read(n)).digest()==sha256((root/n).read_bytes()).digest()
        (root/names[0]).write_text('updated')
        assert sha256(z.read('plan.txt')).digest()!=sha256((root/'plan.txt').read_bytes()).digest()
    print('Устарел plan.txt')

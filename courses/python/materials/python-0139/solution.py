import argparse
from pathlib import Path
from shutil import copy2
from tempfile import TemporaryDirectory
p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');a=p.parse_args()
with TemporaryDirectory() as dir_:
    root=Path(dir_); incoming=root/'incoming';incoming.mkdir()
    for n in ('lesson.txt','grades.csv','README'):(incoming/n).write_text('synthetic')
    for src in sorted(incoming.iterdir()):
        category=src.suffix[1:] or 'other'
        dest=root/'copies'/category/src.name
        print(src.name,'→',category)
        if a.apply:
            dest.parent.mkdir(parents=True,exist_ok=True)
            copy2(src,dest);assert dest.read_bytes()==src.read_bytes()
        assert src.exists()
print('Исходники сохранены')

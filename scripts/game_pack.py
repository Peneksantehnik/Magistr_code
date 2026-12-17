"""Build and verify the two game-course practice series."""
import json,sys
from pathlib import Path
from pc_pack import validate_pc,writeblock

ids={'game':'game-development','unity':'unity-development'}
def lessons(key):
    rows=json.loads(Path('public-content/data/lessons.json').read_text('utf-8'))
    return sorted((r for r in rows if r['courseId']==ids[key]),key=lambda r:r['sortOrder'])
def programme(key):
    return {i:(f'{r["displayNumber"]}. {r["title"]}',r['id']) for i,r in enumerate(lessons(key),1)}
def positions(key,block):
    ls=len(lessons(key))
    assert 1<=block<=(ls+4)//5, block
    return range(5*block-4,min(ls,5*block)+1)
def validate_game(manifest,public,pack_file,check_text,counts,archives):
    key,block=manifest.stem.rsplit('-',1)
    block=int(block)
    validate_pc(manifest,public,pack_file,check_text,counts,archives,programme(key),positions(key,block))

if __name__=='__main__':
    key,block=sys.argv[1],int(sys.argv[2])
    writeblock(block,Path(sys.argv[3]),Path('public-content'),programme(key),positions(key,block),key)

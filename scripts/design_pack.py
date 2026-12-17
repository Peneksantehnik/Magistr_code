"""Batch generation for Design. Combined program numbers stay intact."""
import json,re,sys
from pathlib import Path
from pc_pack import validate_pc,writeblock

def lessons():
    rows=json.loads(Path('public-content/data/lessons.json').read_text('utf-8'))
    return sorted((r for r in rows if r['courseId']=='design'),key=lambda r:r['sortOrder'])

def programme():
    return {i:(f'{r["displayNumber"]}. {r["title"]}',r['id']) for i,r in enumerate(lessons(),1)}

def positions(block):
    assert 1<=block<=7,block
    return range(5*block-4,min(len(lessons()),5*block)+1)

def validate_design(manifest,public,pack_file,check_text,counts,archives):
    block=int(manifest.stem.rsplit('-',1)[1])
    validate_pc(manifest,public,pack_file,check_text,counts,archives,programme(),positions(block))

if __name__=='__main__':
    block=int(sys.argv[1])
    writeblock(block,Path(sys.argv[2]),Path('public-content'),programme(),positions(block),'design')

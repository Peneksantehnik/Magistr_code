ASSETS={'run-summary-starter.svg': 'f161da8369976d80bd799d4d29a117be563b520669f42208b5e52a1b8d41ced9', 'run-summary-example.svg': '3c0ba1b65603552fcb46346b294d5228dc9aaa956d3006e6adf48a21403b8d88', 'shape-classifier-starter.svg': 'bb80bd5d50c93546b1bc166c3b40cb73b6b4ece8a03e40d450e035f413ccf249', 'shape-classifier-example.svg': '33dc20465d9c0bb679f60de0b00b6fd7b6f1d19b3e328e0c08a098fbd0a0399a', 'lamp-return-starter.svg': '9db91d868e3b8b0ed7fc11ba7dfcd1dd1f53e6428fa604a42718b1edce923f67', 'lamp-return-example.svg': 'cd32e1bd04e07b9eb009761084f4903cca6b6a10339416af9f1202d9cd010c0d'}
PACKS={36: {'run-summary-starter.svg': 'f161da8369976d80bd799d4d29a117be563b520669f42208b5e52a1b8d41ced9', 'run-summary-example.svg': '3c0ba1b65603552fcb46346b294d5228dc9aaa956d3006e6adf48a21403b8d88', 'guide.md': '164009520ca43fa3f82267916cc9a632b2758fb1bd7612f32361281c1061b455'}, 37: {'shape-classifier-starter.svg': 'bb80bd5d50c93546b1bc166c3b40cb73b6b4ece8a03e40d450e035f413ccf249', 'shape-classifier-example.svg': '33dc20465d9c0bb679f60de0b00b6fd7b6f1d19b3e328e0c08a098fbd0a0399a', 'guide.md': '164009520ca43fa3f82267916cc9a632b2758fb1bd7612f32361281c1061b455'}, 38: {'lamp-return-starter.svg': '9db91d868e3b8b0ed7fc11ba7dfcd1dd1f53e6428fa604a42718b1edce923f67', 'lamp-return-example.svg': 'cd32e1bd04e07b9eb009761084f4903cca6b6a10339416af9f1202d9cd010c0d', 'guide.md': '164009520ca43fa3f82267916cc9a632b2758fb1bd7612f32361281c1061b455'}}
from hashlib import sha256
from xml.etree import ElementTree as E

def h(data):return sha256(data).hexdigest()
def validate_asset(name,data,check_text):
    check_text(name,data)
    assert h(data)==ASSETS[name],name
    root=E.fromstring(data)
    assert root.tag=='{http://www.w3.org/2000/svg}svg'
    assert len(root.findall('{http://www.w3.org/2000/svg}text'))>=5
    assert {q.tag.rsplit('}',1)[-1] for q in root.iter()} <= {'svg','title','rect','text','path','circle','polygon'}

def validate_archive(n,z,check_text):
    assert set(z.namelist())=={'README.md',*('solution/'+f for f in PACKS[n])}
    check_text('README.md',z.read('README.md'))
    for f,digest in PACKS[n].items():
        data=z.read('solution/'+f); assert h(data)==digest
        if f in ASSETS:validate_asset(f,data,check_text)
        else:check_text(f,data)

ASSETS={'postal-grid-starter.svg': '4c471e433f1c1bef159e5c7db3ac4c89dfcf8e1385480fcb4a62ad30d0b47858', 'postal-grid-example.svg': 'a318f79d9a4273b194fa772b0b82d91f03c9c73bec9bf254e4e9f9a7b7578555', 'token-trace-starter.svg': '8a62f96966d1afbc9dbd2e6f4987d51bc6b83501366e18c69c217fc20804deef', 'token-trace-example.svg': '45f5517dde8101cfd0559d61c8a12a9b2da6bf9eeb0d6b4bbfa789c6e8e43f0a', 'beacon-loop-starter.svg': '76e778c3b8758be3dcc0156c7d737cc4466d52b21ca7f2f5f774b606f344ae1c', 'beacon-loop-example.svg': '88dead9dc8f230f22f720b3d2671c781134102b90ea04743a2e20e3d89f80586', 'entry-logic-starter.svg': '89a3538ffcc038b173068d76744d5bd1d7c799ddfd7d60a019bd5d9ee922d850', 'entry-logic-example.svg': '63321e75ee3e8a90eff4bdfb7db9e5ee12b29bbc4de85869748d456efea01b38'}
PACKS={32: {'postal-grid-starter.svg': '4c471e433f1c1bef159e5c7db3ac4c89dfcf8e1385480fcb4a62ad30d0b47858', 'postal-grid-example.svg': 'a318f79d9a4273b194fa772b0b82d91f03c9c73bec9bf254e4e9f9a7b7578555', 'guide.md': '164009520ca43fa3f82267916cc9a632b2758fb1bd7612f32361281c1061b455'}, 33: {'token-trace-starter.svg': '8a62f96966d1afbc9dbd2e6f4987d51bc6b83501366e18c69c217fc20804deef', 'token-trace-example.svg': '45f5517dde8101cfd0559d61c8a12a9b2da6bf9eeb0d6b4bbfa789c6e8e43f0a', 'guide.md': '164009520ca43fa3f82267916cc9a632b2758fb1bd7612f32361281c1061b455'}, 34: {'beacon-loop-starter.svg': '76e778c3b8758be3dcc0156c7d737cc4466d52b21ca7f2f5f774b606f344ae1c', 'beacon-loop-example.svg': '88dead9dc8f230f22f720b3d2671c781134102b90ea04743a2e20e3d89f80586', 'guide.md': '164009520ca43fa3f82267916cc9a632b2758fb1bd7612f32361281c1061b455'}, 35: {'entry-logic-starter.svg': '89a3538ffcc038b173068d76744d5bd1d7c799ddfd7d60a019bd5d9ee922d850', 'entry-logic-example.svg': '63321e75ee3e8a90eff4bdfb7db9e5ee12b29bbc4de85869748d456efea01b38', 'guide.md': '164009520ca43fa3f82267916cc9a632b2758fb1bd7612f32361281c1061b455'}}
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

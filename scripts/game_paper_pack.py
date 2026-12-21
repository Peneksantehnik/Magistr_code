ASSETS={'wind-map-starter.svg': '8d6b9efad61c8d3c942133f7b1a757db2354d0838a5697bc7d1c8d4c1f4ab774', 'wind-map-example.svg': 'ab8a6b299a5af04174a7a7b3cb96de2793585790d83aaf698eaad102f014651f', 'guide-search-starter.svg': 'da495a7dd760535f18f7ff1872aeb2689d9024301f46c9a0bafb71a835af1dc7', 'guide-search-example.svg': '77c9623553fd8b91d321168028378e4a7721cbe354a0ab0f4bde6cf8159fcb64', 'mod-safety-starter.svg': '8370d8696e99aa1ebb419a6f543206dada8f345b14a24786de9659004ae789f6', 'mod-safety-example.svg': 'f59d87f9be72bbd82922072b81b071f542f044c7155efe0c5bbbaec4c8cf71e2', 'relay-signals-starter.svg': '56effdbffdbe4d576f01287194f967b91b15128a0397345da981972eaede46ed', 'relay-signals-example.svg': '531567b4577d0e20c21dcde072d589c5239eecc2fa4ca3cf75bcb03360061d02'}
PACKS={7: {'wind-map-starter.svg': '8d6b9efad61c8d3c942133f7b1a757db2354d0838a5697bc7d1c8d4c1f4ab774', 'wind-map-example.svg': 'ab8a6b299a5af04174a7a7b3cb96de2793585790d83aaf698eaad102f014651f', 'guide.md': '698475ddcbab746aeaf166b86de7828d83a6321ea4f715b130925813f9d3bed7'}, 10: {'guide-search-starter.svg': 'da495a7dd760535f18f7ff1872aeb2689d9024301f46c9a0bafb71a835af1dc7', 'guide-search-example.svg': '77c9623553fd8b91d321168028378e4a7721cbe354a0ab0f4bde6cf8159fcb64', 'guide.md': 'e64e8c7f0f226ed041d384c417c4bf6cde966cf0a7bb748e0da3774fcbafc543'}, 11: {'mod-safety-starter.svg': '8370d8696e99aa1ebb419a6f543206dada8f345b14a24786de9659004ae789f6', 'mod-safety-example.svg': 'f59d87f9be72bbd82922072b81b071f542f044c7155efe0c5bbbaec4c8cf71e2', 'guide.md': 'e64e8c7f0f226ed041d384c417c4bf6cde966cf0a7bb748e0da3774fcbafc543'}, 12: {'relay-signals-starter.svg': '56effdbffdbe4d576f01287194f967b91b15128a0397345da981972eaede46ed', 'relay-signals-example.svg': '531567b4577d0e20c21dcde072d589c5239eecc2fa4ca3cf75bcb03360061d02', 'guide.md': '698475ddcbab746aeaf166b86de7828d83a6321ea4f715b130925813f9d3bed7'}}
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

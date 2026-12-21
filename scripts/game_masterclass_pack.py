ASSETS={'table-score-starter.svg': '3774b0a5e4440e99195d13a36c580b6ec54db966de56721e94ae4410dfeb2642', 'table-score-example.svg': '5c6387f2bb5100a7092dd93d8eff260a4b02f569813eec56a46fcf62e2f1142a', 'expedition-tokens-starter.svg': '7ed08d280aa6d946715c08961ac1010046751e53f6814ed727310cb59dc2ea5e', 'expedition-tokens-example.svg': '6a3b2b8ff075dc2fb419041caf7e0e06401f4053219feed2f79c8feb32aa5453', 'library-grid-starter.svg': 'e2e719cc3dfae6e746dc016ebe7e7e465301e02c0800c5289a96d669f13a3bdc', 'library-grid-example.svg': '1465a6c9e276a17a8e928bab0841882ce56056da8d46772d884891195756e3de', 'gate-logic-starter.svg': 'fb76326814b72cb092979cf82c4aab1d7b2be8dd9770fa772aeea79db34d3d3e', 'gate-logic-example.svg': 'cf07c205db5da0d41e46ed8ba3cf65d53f806a8655ef5a47364a46ab18fe9ec2'}
PACKS={64: {'table-score-starter.svg': '3774b0a5e4440e99195d13a36c580b6ec54db966de56721e94ae4410dfeb2642', 'table-score-example.svg': '5c6387f2bb5100a7092dd93d8eff260a4b02f569813eec56a46fcf62e2f1142a', 'guide.md': 'c19c07554141a68b0b73908a699d47207077878b09d283af5c993f742d6522aa'}, 65: {'expedition-tokens-starter.svg': '7ed08d280aa6d946715c08961ac1010046751e53f6814ed727310cb59dc2ea5e', 'expedition-tokens-example.svg': '6a3b2b8ff075dc2fb419041caf7e0e06401f4053219feed2f79c8feb32aa5453', 'guide.md': 'c19c07554141a68b0b73908a699d47207077878b09d283af5c993f742d6522aa'}, 66: {'library-grid-starter.svg': 'e2e719cc3dfae6e746dc016ebe7e7e465301e02c0800c5289a96d669f13a3bdc', 'library-grid-example.svg': '1465a6c9e276a17a8e928bab0841882ce56056da8d46772d884891195756e3de', 'guide.md': 'c19c07554141a68b0b73908a699d47207077878b09d283af5c993f742d6522aa'}, 67: {'gate-logic-starter.svg': 'fb76326814b72cb092979cf82c4aab1d7b2be8dd9770fa772aeea79db34d3d3e', 'gate-logic-example.svg': 'cf07c205db5da0d41e46ed8ba3cf65d53f806a8655ef5a47364a46ab18fe9ec2', 'guide.md': 'c19c07554141a68b0b73908a699d47207077878b09d283af5c993f742d6522aa'}}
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

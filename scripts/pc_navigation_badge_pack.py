from hashlib import sha256

ASSETS={6: {'table-left-starter.png': '7e6e02d0cfb619d8b7e6e4fdcf6769732be8142b6602f85f408af3ddf1168494', 'table-right-starter.png': 'eca517611e5ca2c2c2edd1916f650a63c6f19503cc8ce54d5782465ce68c2408', 'table-left-example.png': 'df0146839a13e21b7e6b08e3557ff76dbbf025633d7058d66749dd42ec36660b', 'table-right-example.png': 'b59e5c37dcd8ddc14be67ee5f15721b4c1a589e7005b450f2c3f7dd074551dc1'}, 36: {'workshop-badge.svg': '2f0f5b7538f87998175aeead92e2ac0ee69b4e72f4f4c57aa9aea8e4c4bd9f1f', 'workshop-sketch.svg': '924e190dc935626248424e6d32dd9d4ed106fe1756d2f581aeb5424704ba808e', 'workshop-badge.png': '450b960ec88d755be133b962ca0ca71451202aeab7c5c8e1650ff3624126bc84', 'workshop-badge-48.png': 'a66d93a8cae2e678b0af7e8c85d4731cabd250a0ec5af688652c53ec99940c9c'}}
OLD={6: ['README.md', 'solution/Пример-описания.txt'], 36: ['README.md', 'solution/пример-приёмки.txt']}

def validate_asset(n,name,data,check_text):
    assert ASSETS[n][name]==sha256(data).hexdigest()
    if name.endswith('.svg'): check_text(name,data)
    else: assert data[:8]==b"\x89PNG\r\n\x1a\n"
def validate_archive(n,z,check_text):
    assert set(z.namelist())==set(OLD[n])|{'solution/'+x for x in ASSETS[n]}
    for x in OLD[n]: check_text(x,z.read(x))
    for x in ASSETS[n]: validate_asset(n,x,z.read('solution/'+x),check_text)

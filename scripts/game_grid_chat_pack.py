from hashlib import sha256

LABS={18: ('game-18-grid-lab.html', '97ed675ca0becdd250b6bf18fd9b2e5625fd71e4dcf16cafcaab64aa7fd9f779'), 19: ('game-19-grid-lab.html', '5b4d663634c9d2b0ae74b2e7410da36166f3baf69b184dd73643820669b4ee62'), 20: ('game-20-grid-lab.html', 'daf6c033d9218e98a82a51cee02c069345d8edcad1274c29e898ee52b4aa45d8')}

def validate_archive(n,z,check_text):
    name,digest=LABS[n]
    assert set(z.namelist())=={'README.md','solution/'+name}
    check_text('README.md',z.read('README.md'))
    validate_asset(n,name,z.read('solution/'+name),check_text)

def validate_asset(n,name,data,check_text):
    assert LABS[n][0]==name and sha256(data).hexdigest()==LABS[n][1]
    check_text(name,data)

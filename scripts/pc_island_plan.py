from hashlib import sha256

ASSETS={'floating-islands-plan.svg': '8736a5dbd68fd29ad4afd737db23ae4cad9797205d80c32805efb32e9c346248', 'floating-islands-profile.svg': '59a2817599218ce6d07fa7b004e302557480d962463bf11189de9dbd709507c9'}
OLD=['README.md', 'solution/План-и-контроль.txt']

def validate_asset(name,data,check_text):
    assert ASSETS[name]==sha256(data).hexdigest()
    check_text(name,data)
def validate_archive(z,check_text):
    assert set(z.namelist())==set(OLD)|{'solution/'+x for x in ASSETS}
    for x in OLD: check_text(x,z.read(x))
    for x in ASSETS: validate_asset(x,z.read('solution/'+x),check_text)

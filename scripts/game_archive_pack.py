ASSETS={'archive-plan-starter.svg': '8d895e4ef09a9e1046875082b94d860ce5c2b169963ba4f99226e8e7267fb294', 'archive-plan-example.svg': 'fa73e035418a136474836d20fabeb0850394d661ecd49066ec99c38e85574b70', 'archive-gray-example.rbxlx': '27505c45649dfcd81a479c275b296c3fbec6e73ba8e1b834bb8ab7b4edba2301', 'archive-gray-starter.rbxlx': '9c94f6a93ff6d600637f803e09d49312af1298fa4f0f37857592cdfd6d744a2b', 'archive-ui-example.rbxlx': '616334dac60785306055638b2273ce19d6137ef994c94fce0a7fb2fa7921e315', 'archive-ui-starter.rbxlx': '27505c45649dfcd81a479c275b296c3fbec6e73ba8e1b834bb8ab7b4edba2301', 'archive-test-template.csv': '2cb2a6f8c15688c49bd0ed71782286bbb5efc10ca800951048ef46e5b6daa538', 'archive-final.rbxlx': '616334dac60785306055638b2273ce19d6137ef994c94fce0a7fb2fa7921e315', 'archive-frame-1.svg': '136e1b1961cd6caecc7ce24d7c2938c64865083f3aaade6f83ad6b8f134e7ba8', 'archive-frame-2.svg': '368d54cfe4ed65cde80e8dab540f6d9f98f42afcf9837f8a845705a4f1f63198', 'archive-frame-3.svg': '3190b3cf22bccecf66e59281177ee66e890b25fc2bb72c0c5e24686c346d25b5'}
PACKS={59: {'archive-plan-starter.svg': '8d895e4ef09a9e1046875082b94d860ce5c2b169963ba4f99226e8e7267fb294', 'archive-plan-example.svg': 'fa73e035418a136474836d20fabeb0850394d661ecd49066ec99c38e85574b70', 'guide.md': '689e547256c4e302af9fa3ee74f138f11af35cbcd5551d2cbfcbdb738bddc566'}, 60: {'archive-gray-example.rbxlx': '27505c45649dfcd81a479c275b296c3fbec6e73ba8e1b834bb8ab7b4edba2301', 'archive-gray-starter.rbxlx': '9c94f6a93ff6d600637f803e09d49312af1298fa4f0f37857592cdfd6d744a2b', 'archive.client.luau': '598bc8b215d270eb910bd72d6666eec14bd121a63213805ed59a25a18da1f92a', 'archive.server.luau': 'a7dde2475461247691be213f6afcbc362bcdd7aa4e3de309dc975a583a8fcf57', 'archive-checklist.csv': '2cb2a6f8c15688c49bd0ed71782286bbb5efc10ca800951048ef46e5b6daa538', 'guide.md': '691ac75b8ed30858126c4ceea0b12162610636e5c464109e2147c798eaef81d5'}, 61: {'archive-ui-example.rbxlx': '616334dac60785306055638b2273ce19d6137ef994c94fce0a7fb2fa7921e315', 'archive-ui-starter.rbxlx': '27505c45649dfcd81a479c275b296c3fbec6e73ba8e1b834bb8ab7b4edba2301', 'archive.client.luau': '48dd26fa9dcabf652de96fa674b1eb04cab305e91782c0460b8a53d5d90cf115', 'archive.server.luau': 'a7dde2475461247691be213f6afcbc362bcdd7aa4e3de309dc975a583a8fcf57', 'guide.md': 'f8c3f5e220f911d9e21fd20d856c500ba626eac704549314c78ca9ca8aab5e8a'}, 62: {'archive-test-template.csv': '2cb2a6f8c15688c49bd0ed71782286bbb5efc10ca800951048ef46e5b6daa538', 'guide.md': 'ad8e25e97f73003a71c318a5c7be3df707d2e6ea39cc0ca3880b3b2fca8c18ed'}, 63: {'archive-final.rbxlx': '616334dac60785306055638b2273ce19d6137ef994c94fce0a7fb2fa7921e315', 'archive-frame-1.svg': '136e1b1961cd6caecc7ce24d7c2938c64865083f3aaade6f83ad6b8f134e7ba8', 'archive-frame-2.svg': '368d54cfe4ed65cde80e8dab540f6d9f98f42afcf9837f8a845705a4f1f63198', 'archive-frame-3.svg': '3190b3cf22bccecf66e59281177ee66e890b25fc2bb72c0c5e24686c346d25b5', 'archive.client.luau': '48dd26fa9dcabf652de96fa674b1eb04cab305e91782c0460b8a53d5d90cf115', 'archive.server.luau': 'a7dde2475461247691be213f6afcbc362bcdd7aa4e3de309dc975a583a8fcf57', 'archive-checklist.csv': '2cb2a6f8c15688c49bd0ed71782286bbb5efc10ca800951048ef46e5b6daa538', 'guide.md': '5e7d9c7bb598f65dac099a2180e05d1d58365b5c9bf2b888e9df64857480e00a'}}
from hashlib import sha256
from xml.etree import ElementTree as E

def h(data):return sha256(data).hexdigest()
def validate_asset(name,data,check_text):
    assert 20<len(data)<50000 and h(data)==ASSETS[name],name
    if name.endswith('.csv'):
        validate_checklist(data)
        return
    check_text(name,data)
    root=E.fromstring(data)
    if name.endswith('.svg'):
        assert root.tag=='{http://www.w3.org/2000/svg}svg' and len(root.findall('{http://www.w3.org/2000/svg}text'))>=4
        return
    assert root.tag=='roblox' and root.get('version')=='4'
    D=lambda e:e.findtext('Properties/string[@name="Name"]')
    assert {'StampArchive','A','B','C','Start','Finish','Reset'} <= {D(x) for x in root.iter('Item')}
    hooks=[x for x in root.iter('Item') if x.attrib['class'] in ('Script','LocalScript')]
    if name=='archive-gray-starter.rbxlx':assert not hooks
    else:
        assert len(hooks)==2 and {x.attrib['class'] for x in hooks}=={'Script','LocalScript'}
        known={h for v in PACKS.values() for f,h in v.items() if f.endswith('.luau')}
        assert {h(x.findtext('Properties/string[@name="Source"]').encode()) for x in hooks} <= known

def validate_checklist(data):
    import csv,io
    rows=list(csv.reader(io.StringIO(data.decode('utf-8-sig')),delimiter=';'))
    assert len(rows)==9 and rows[0]==['№','Старт','Действия','Ожидаемо','Фактически','Вердикт']
    assert all(len(r)==6 and r[0]==str(i) and all(r[1:4]) and r[4:]==['',''] for i,r in enumerate(rows[1:],1))

def validate_archive(n,z,check_text):
    assert set(z.namelist())=={'README.md',*('solution/'+f for f in PACKS[n])}
    check_text('README.md',z.read('README.md'))
    for f,digest in PACKS[n].items():
        data=z.read('solution/'+f); assert h(data)==digest
        if f in ASSETS:validate_asset(f,data,check_text)
        elif f=='archive-checklist.csv':validate_checklist(data)
        else:check_text(f,data)

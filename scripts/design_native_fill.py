"""Pin reviewed PSD, SVG and PNG student packs for design 17, 19, 21."""
import hashlib
import struct
from xml.etree import ElementTree as ET

ASSETS={'museum-retouch-starter.psd': ('c13d9fb5e73d913f806e1e1739d9107919f82d5c936970ebf79f719a8fe33469', 17, 49979),
 'museum-retouch-example.psd': ('3c5ab22d081a20456f774a50606d6bb383584632c782acdb4ced7042e798ba13', 17, 49468),
 'retouch-before.png': ('4b207cf13bfcb0c93bfc9d45c06f34ea05af333f9c1934a8f64f113632453a3f', 17, 3160),
 'retouch-after.png': ('64db985ea4e22862e1718cfe9ea48867b30ec89d3a21719fddd697320ae4753f', 17, 2192),
 'retouch-interventions.csv': ('9ebe215e46f1cbd2609c0f005255ffbbab2e4bf50e82fcf320c3ee4de9d9dda9', 17, 713),
 'museum-icons-starter.svg': ('34631b126878ab304487a5e376ed98e56bcb0fdd65317177765a60213d26a84f', 19, 1325),
 'museum-icons-example.svg': ('c34c9213b5c57f0517e9c459fa8bdf3e17189299c6078916e454034b79eab404', 19, 1022),
 'museum-icons-preview.png': ('cf6dee5764bd2229e0b31f28cc0a7f555b46e0cbc31caba2528ca2ca44a6635e', 19, 1298),
 'workshop-stickers-starter.svg': ('f3c070a742bbaf5810c46d3d775b236e5892f6c9070cacb0c1b59cbbfd48e67a', 21, 1765),
 'workshop-stickers-editable.svg': ('7ffb071c34bf95cdaf8f6a76e23cbaec736b3664c7654307040cf914a7aaff6f', 21, 2524),
 'workshop-stickers-sheet.png': ('a076d6a0140cb43c9d8bea38cf031a487cb989380596db9e8b27b89057925038', 21, 4865),
 'workshop-done.png': ('411eb149ab858281f06b9e5ae68b3b8b40ce6592107649d5d973fe49a557b05b', 21, 2636),
 'workshop-pause.png': ('e80dae31c31bcd3fbedbe32dd64669e2a15a452ed08c638867dffbfadded09f0', 21, 1896),
 'workshop-help.png': ('493f123f8b9f59c16fecdbaac588a5352936cf00c87dcad00b1001a7f9a2a5e1', 21, 2744),
 'workshop-detail.png': ('d32e7a4a02edfaa42c46e2152b43f364ce97fd777feb63ca67ec6ea9047203f0', 21, 2113)}

PACKS={'design-04/16': {'README.md': '81b0c99688444f62cd2b7d8ebc7815e5745f5605c9d04fa26cee5636d0f35e10',
                  'solution/карточка.svg': '6ba7253405ff9c784f62a1d31ff8e16d4b661f05176c4a9c4a5b8d27e3331447',
                  'solution/museum-retouch-starter.psd': 'c13d9fb5e73d913f806e1e1739d9107919f82d5c936970ebf79f719a8fe33469',
                  'solution/museum-retouch-example.psd': '3c5ab22d081a20456f774a50606d6bb383584632c782acdb4ced7042e798ba13',
                  'solution/retouch-before.png': '4b207cf13bfcb0c93bfc9d45c06f34ea05af333f9c1934a8f64f113632453a3f',
                  'solution/retouch-after.png': '64db985ea4e22862e1718cfe9ea48867b30ec89d3a21719fddd697320ae4753f',
                  'solution/retouch-interventions.csv': '9ebe215e46f1cbd2609c0f005255ffbbab2e4bf50e82fcf320c3ee4de9d9dda9',
                  'solution/native-guide.md': 'ff3d053a309b1c2b03b8be96b11fcf29b0be875ab133e18d608c25353e11ead3'},
 'design-04/18': {'README.md': 'a4b1fe25734c55a06b530f3e5644ae3f4d665041afa539cfa5cf442e89ab7954',
                  'solution/плитки.svg': '258e6271b4048d812ecb5d3d998bdc112ecb59a098d6d6cc437c2b96e550f550',
                  'solution/museum-icons-starter.svg': '34631b126878ab304487a5e376ed98e56bcb0fdd65317177765a60213d26a84f',
                  'solution/museum-icons-example.svg': 'c34c9213b5c57f0517e9c459fa8bdf3e17189299c6078916e454034b79eab404',
                  'solution/museum-icons-preview.png': 'cf6dee5764bd2229e0b31f28cc0a7f555b46e0cbc31caba2528ca2ca44a6635e',
                  'solution/native-guide.md': 'c92acbcc6727141dcf54a2df3b023b1ae4e20acc363451fbccac90bc223c2066'},
 'design-04/20': {'README.md': '16de99d15d7bae800b126b50ae2b2a531e0a8a35ad2c1c583cb06e7a96829310',
                  'solution/готово.svg': '4d001ed7c2d5775b904f7974ea8faccdb549fd2a6532b70664e4ebbbefd6001c',
                  'solution/workshop-stickers-starter.svg': 'f3c070a742bbaf5810c46d3d775b236e5892f6c9070cacb0c1b59cbbfd48e67a',
                  'solution/workshop-stickers-editable.svg': '7ffb071c34bf95cdaf8f6a76e23cbaec736b3664c7654307040cf914a7aaff6f',
                  'solution/workshop-stickers-sheet.png': 'a076d6a0140cb43c9d8bea38cf031a487cb989380596db9e8b27b89057925038',
                  'solution/workshop-done.png': '411eb149ab858281f06b9e5ae68b3b8b40ce6592107649d5d973fe49a557b05b',
                  'solution/workshop-pause.png': 'e80dae31c31bcd3fbedbe32dd64669e2a15a452ed08c638867dffbfadded09f0',
                  'solution/workshop-help.png': '493f123f8b9f59c16fecdbaac588a5352936cf00c87dcad00b1001a7f9a2a5e1',
                  'solution/workshop-detail.png': 'd32e7a4a02edfaa42c46e2152b43f364ce97fd777feb63ca67ec6ea9047203f0',
                  'solution/workshop-done.svg': '932ef358414c7d805d3dac84cab571e819958aaa0751a0f840c48ce3d1c6786f',
                  'solution/workshop-pause.svg': '64100dd4581bf33eae03f2f69dcc5964b20fef54ead722dd944b1247399a263a',
                  'solution/workshop-help.svg': 'c92b193ee0c3e5cfda0895e3634d970dc7a645bdb4533e6b1091866aed6b9f0c',
                  'solution/workshop-detail.svg': 'f7dc22ee1107931067d8cc77fc0f58d20bc5ad1d687098aa64a571f5253313fc',
                  'solution/native-guide.md': '10260f638a6623c8897305b850c1e9fced68078ee30007df267421147952bf4f'}}
def sha(data):
    return hashlib.sha256(data).hexdigest()

def validate_asset(name,data,check_text):
    expected,display,length=ASSETS[name]
    assert len(data)==length and sha(data)==expected
    if name.endswith('.psd'):
        assert display==17 and 1000<len(data)<55000
        assert struct.unpack_from('>4sH6sHIIHHII',data)==(b'8BPS',1,bytes(6),3,240,400,8,3,0,0)
        layer_total=struct.unpack_from('>I',data,34)[0]
        layer_info,count=struct.unpack_from('>Ih',data,38)
        assert count==4 and 6<layer_info<layer_total<len(data)-40
        assert data[38+layer_total:40+layer_total]==bytes((0,1))
    elif name.endswith('.svg'):
        validate_svg(name,data,check_text)
    elif name.endswith('.png'):
        assert data.startswith(b'\x89PNG\r\n\x1a\n') and data[12:16]==b'IHDR' and len(data)<6000
        size=(400,240) if display==17 else (240,80) if display==19 else (512,128) if name.endswith('-sheet.png') else (128,128)
        assert struct.unpack_from('>II',data,16)==size
        assert data[24]==8 and data[25]==6
    else:
        assert display==17 and name=='retouch-interventions.csv'
        assert data.count(b'\r\n')==4
        check_text(name,data)

def validate_svg(name,data,check_text):
    check_text(name,data)
    root=ET.fromstring(data)
    assert root.tag=='{http://www.w3.org/2000/svg}svg' and len(data)<5000
    assert all(n.tag.split('}')[-1] in {'svg','title','desc','g','defs','mask','rect','circle','path','polyline'} for n in root.iter())
    dims=root.get('width'),root.get('height')
    assert dims in {('400','240'),('240','80'),('512','128'),('128','128')}
    for n in root.iter():
        for k,v in n.attrib.items():
            assert not any(term in k for term in ('href','style','src')) and not k.startswith('on')
            assert 'url(' not in v or v=='url(#cut)'

def validate_archive(folder,z,check_text):
    known=PACKS[folder]
    assert set(z.namelist())==set(known) and len(z.infolist())==len(known)
    for member,digest in known.items():
        info=z.getinfo(member)
        assert info.flag_bits&1==0 and 0<info.file_size<=55000
        data=z.read(info)
        assert sha(data)==digest
        name=member.split('/')[-1]
        if name in ASSETS:
            validate_asset(name,data,check_text)
        elif name.endswith('.svg'):
            validate_svg(name,data,check_text)
        else:
            assert name.endswith('.md') and len(data)<2500
            check_text(name,data)

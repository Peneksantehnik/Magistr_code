"""Validate the offline assets in the five linked brand lessons."""
import hashlib
import re
import struct
import xml.etree.ElementTree as ET
from web_later import ExampleHtml

ASSETS = {'passport-starter.svg': '5a0b79c8c114fb3fdb6345989bf3ac84b17980a85670d03e51163b6a9b75d1f2', 'passport-example.svg': '721a235021e823840293edad68d2778f4b3d5c698c44fff1264e678ca6c35194', 'board-starter.svg': '5bbb431b8f41658b178a17e3c27835a3e1eb13918e7994a4fe671fd6ad9b2df6', 'board-example.svg': '14b946f0bafedbb5391222ba2f9f30c89f49fc7f3095b708e54aed925d01560e', 'mark-grid.svg': 'de6415b7041f7e15849778e990583a995aaa804018fe47ebfc908853aac12ced', 'mark.svg': '9a47b520eed68df8577103b1a6868dd43c49afaf69bf485616b6988edcf8e4e4', 'mark-horizontal.svg': '1387bc8f5961f273028642189a8d677c8098fcc38efece64ee4b7862b0a4899d', 'mark-inverse.svg': 'accc9573e774da0d8be6b0cda6c704964b4be5dbdbd75350ea8d50a67fcfb210', 'mark-size-check.png': '7d214d6086f6850a90b46984b1e16d2b9f55668e6f31bf69396e71d05f15faef', 'mark-16.png': 'a1814883066eeb92132c1b8c8afebdb72a8459d9799446e3b55d1f1ae0ca829d', 'mark-48.png': '5da788ede840c8331dfb8c5b02628a0e725f773725e1d21003118a3bb9f2a2f3', 'mark-inverse-16.png': 'd697c84c9514772ff391273b1ead23893c2d2d0faa49b41acbfba475853e7006', 'mark-inverse-48.png': '324d869bbece2f0f32f00d01e8f09c969e4c481bcf69d01f57bde2a31f020c93', 'touchpoint-starter.svg': 'b12529ab5e4e2c17f6824f96f9b77bb8e50004f18c073faf160f234e492841bc', 'touchpoint-plan.svg': 'e4bdfadd20fbc9106c5aa74f9ada4b0f0a532cecefa0f1aa61229c8715ae6b95', 'wayfinding.svg': 'ab9012f92f035ddc21e138362ab68feec3cdf0f08cb7abfef67ac5e7d667349a', 'bookmark.svg': '01eb12baa222b8ed91c62bae9ad10ab2686705a11fdd99953c4212f83314cf03', 'hours.svg': 'd7886a0db3393d54300f38b9531471038b38d8abff185f48099a0c02905c604c', 'thanks.svg': 'c5857e6783053c32162210d2cf467f00a9220f3069ce9c92f9f6ce81448da6a6', 'announcement.svg': '93d05cc6d3fdbdc6e1ac284ea6805974989b86eee976c77f1e3b9994071bda99', 'defense-checklist.svg': 'd07296a63869164e3019fe747958c92d08e25e98dbafee24aeb26b67fbd09f46', 'defense-preview.html': '5d3a8f2c8f4e01949a37903ea5145470dadc573c9ea1bbadc102bdbb223a66fc'}
PACKS = {31: ['passport-starter.svg', 'passport-example.svg'], 32: ['board-starter.svg', 'board-example.svg'], 33: ['mark-grid.svg', 'mark.svg', 'mark-horizontal.svg', 'mark-inverse.svg', 'mark-size-check.png', 'mark-16.png', 'mark-48.png', 'mark-inverse-16.png', 'mark-inverse-48.png'], 34: ['touchpoint-starter.svg', 'touchpoint-plan.svg', 'wayfinding.svg', 'bookmark.svg', 'hours.svg', 'thanks.svg', 'announcement.svg'], 35: ['defense-checklist.svg', 'defense-preview.html', 'passport-starter.svg', 'passport-example.svg', 'board-starter.svg', 'board-example.svg', 'mark-grid.svg', 'mark.svg', 'mark-horizontal.svg', 'mark-inverse.svg', 'mark-size-check.png', 'touchpoint-starter.svg', 'touchpoint-plan.svg', 'wayfinding.svg', 'bookmark.svg', 'hours.svg', 'thanks.svg', 'announcement.svg']}

def validate_asset(name,data,check_text):
    if name=='guide.md':
        assert len(data)<5000
        check_text(name,data)
        return
    assert 180<len(data)<37000 and hashlib.sha256(data).hexdigest()==ASSETS[name]
    if name.endswith('.png'):
        assert data[:8]==b'\x89PNG\r\n\x1a\n'
        dimensions=struct.unpack_from('>II',data,16)
        assert dimensions==(840,380) if name=='mark-size-check.png' else dimensions in {(16,16),(48,48)}
        return
    check_text(name,data)
    if name.endswith('.svg'):
        root=ET.fromstring(data)
        assert root.tag=='{http://www.w3.org/2000/svg}svg'
        for node in root.iter():
            assert node.tag.split('}')[-1] in {'svg','title','rect','text','path','circle','g'}
            assert not any(key.startswith('on') or any(s in key for s in ('href','src','style')) for key in node.attrib)
        return
    assert name=='defense-preview.html'
    assert not re.search(br'<(?:script|iframe|object|embed|link|base|form)\b|\son[a-z]+\s*=|src\s*=|http-equiv|url\s*\(',data,re.I)
    parser=ExampleHtml()
    parser.feed(data.decode('utf8'))
    parser.close()
    assert set(parser.refs)=={'#brief','#ideas','#marks','#use','#check'}
    assert all(ref[1:] in parser.ids for ref in parser.refs)

def validate_archive(n,z,check_text):
    names=PACKS[n]+['guide.md']
    assert set(z.namelist())=={'README.md',*('solution/'+name for name in names)}
    check_text('README.md',z.read('README.md'))
    for name in names:
        key='solution/'+name
        assert z.getinfo(key).file_size<37000
        validate_asset(name,z.read(key),check_text)

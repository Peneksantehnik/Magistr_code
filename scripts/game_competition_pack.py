"""Validate the three authored competition-preparation samples."""
import hashlib
from xml.etree import ElementTree as ET

ASSETS={'station-check.csv': 'de9f08dd72ff0b745b95e549d342caa04e6102d5bbacff343c1521ee5715fe0f', 'station.html': '71debf202de16c7a4c37b671611f38dbd93145ba73953bc62812f3ca66993795', 'playtest-journal.csv': 'f5a2cd4599f1ca7dd929353ca818e30fb71c8a51cfbd65a7aa744c031bf49acc', 'museum-gate.html': '73d32e84aa84c4d8683b33bcfc9ef99af1683fc5b7f20eaa5102e54f653d7bb7', 'show-run.csv': 'd355cee03346758a9386a9d57891714f7993328c0db0c7cdb4ab415e60a4558a', 'storyboard.svg': 'f3788729ab4e2acc64264159af7e2f374210fcb96ede3cb7f750d7481a9bbbe0', 'delivery.html': 'c4c71320c8e4a917bb73913bd3803204156c0ccf6238043b4411505d2a25cb49'}

def validate_asset(name,data,check_text):
    check_text(name,data)
    assert len(data)<18000 and hashlib.sha256(data).hexdigest()==ASSETS[name],name
    if name.endswith('.html'):
        assert b"default-src 'none'" in data and b"connect-src 'none'" in data and b"form-action 'none'" in data
        assert data.count(b'<script>')==data.count(b'</script>')==1
        assert not any(x in data for x in (b'<script src',b'<form',b'<iframe',b'fetch(',b'https://',b'http://'))
    if name.endswith('.csv'):
        assert data.startswith(b'\xef\xbb\xbf')
        assert len(data.decode('utf-8-sig').splitlines()) in (4,6)
    if name.endswith('.svg'):
        svg=ET.fromstring(data)
        assert svg.get('viewBox')=='0 0 900 335' and svg.get('width')=='900' and svg.get('height')=='335'

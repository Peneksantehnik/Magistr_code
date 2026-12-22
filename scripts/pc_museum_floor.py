from hashlib import sha256

ASSETS={'museum-floor-starter.pdf': 'bc08446868dcfd0976cb5ef6bc037d56a78253f4aaec2dcf68ce9c8cc626a94f', 'museum-floor-example.pdf': '6d65b0988696e5066f08957d45e5f6f189880ad6eb04a52ef25fb5caeaf9dc4f'}
OLD={'README.md': '8715b18a113a55eaf36e45a0d146c37f1a1e58a0589cd6130f4934955a25f050', 'solution/План.txt': 'a03cb8933692d443560b1eb7df75bd64e443f59aa335b3e6c35decdac7b87353'}
def validate_asset(name,data):
    assert ASSETS[name]==sha256(data).hexdigest()
    assert data.startswith(b'%PDF-1.') and data.rstrip().endswith(b'%%EOF')
    assert all(token not in data for token in (b'/JavaScript',b'/OpenAction',b'/EmbeddedFile',b'/Launch'))
def validate_archive(z,check_text):
    assert z.testzip() is None
    assert len(z.namelist())==len(OLD)+len(ASSETS)
    assert set(z.namelist())==set(OLD)|{'solution/'+x for x in ASSETS}
    for x,sha in OLD.items():
        data=z.read(x)
        assert sha256(data).hexdigest()==sha
        check_text(x,data)
    for x in ASSETS:validate_asset(x,z.read('solution/'+x))

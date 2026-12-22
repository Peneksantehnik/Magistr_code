from hashlib import sha256

ASSETS={43: {'exhibit-card-starter.svg': '42404b4199b5ed5e48ab540fd95cee1d38dde3639d48681772b80d4259226602', 'lunar-card.svg': 'f29848dae54258f50494968a17073f287b9b8364d2328237f0e47a886a5a7747', 'mirror-card.svg': '352eeb04940e0be9d4e3b6f75db9a922ec9b97f0bd4ad7cd8e3fe42c2acc5f65', 'satellite-card.svg': '47c2fdf732f418ad6550dd4a566c605e2a352ca182009299697479bd15b17465'}, 44: {'museum-poster-starter.html': '98c9d80e84140ba0bece721f4be4ec2701f9757c264c8683bb6f4e65ba538c02', 'museum-poster.html': 'ed72926993ce42501115a4c433952015f1383efc04889a99a142689f9b110baf'}, 57: {'museum-guide.html': 'f8cdf6e7d6d8b90cfcae06dbd742fa6b9777c3b22673ad00b3d45c9cbea81728'}}
OLD={43: ['README.md', 'solution/Макет.txt'], 44: ['README.md', 'solution/Спецификация.txt'], 57: ['README.md', 'solution/00-открыть-сначала.txt', 'solution/Залы.txt', 'solution/Контроль.txt']}

def validate_asset(n,name,data,check_text):
    assert ASSETS[n][name]==sha256(data).hexdigest()
    check_text(name,data)

def validate_archive(n,z,check_text):
    assert set(z.namelist())==set(OLD[n])|{'solution/'+x for x in ASSETS[n]}
    for x in OLD[n]: check_text(x,z.read(x))
    for x in ASSETS[n]: validate_asset(n,x,z.read('solution/'+x),check_text)

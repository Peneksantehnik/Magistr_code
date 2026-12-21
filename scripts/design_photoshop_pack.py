"""Identify the pinned, locally authored lesson 15/16/18 Photoshop assets."""
import hashlib
import struct

ASSETS={'exhibit-badges-starter.psd': ('4eb23547afa256135be7ac18a614e0c916eb4294493cebf6bc0c579eb0ca4372', (600, 360), 5, 170000),
 'exhibit-badges.psd': ('92b14aa14777c460f2b501caa5d1e1e418d879cdda8d5091887d91e3581bfa1c', (600, 360), 5, 170000),
 'exhibit-07.png': ('73c301e4990339060940d3a3338bdcc2453d14a1b6351ae93c1a6c792208d12c', (600, 360), 5, 170000),
 'exhibit-12.png': ('dc17de3df53ed0c2c72473368a74b4dd23128fed543aac5772008151962e374c', (600, 360), 5, 170000),
 'guide-15.md': ('62a0bea49f7399435faf76ab6f119a0c3ee5294688d56074f4c77e449f7c20f1', (600, 360), 5, 170000),
 'day-night-starter.psd': ('3c177f23a17bc9b72adb4149b7937fdc262360c65dc5becfe7652cf7bbef2da6', (800, 400), 2, 370000),
 'day-night.psd': ('4874f0ab787de8ddf27e0562c8225e5c4f54edfc7c543053727cc50b39f6ed18', (800, 400), 2, 370000),
 'day-night-mask-on.png': ('08d08902f589703523bb32896ff1a62bb446f2c3369442230d423ed695991db7', (800, 400), 2, 370000),
 'day-night-mask-off.png': ('b95b850a8ddf8131e338eb3062e1e952bc7af1872911a7c7ebad2c2a9e338c71', (800, 400), 2, 370000),
 'guide-16.md': ('892bdabfe9eba36bbed2e34209394a785ac975367b1e6b2e32bad1cce52c969e', (800, 400), 2, 370000),
 'beacon-starter.psd': ('8b08f95857e3f0ca3a04d0ff67492f205fcb8b497ef41e4dec0dc824cdaccf01', (160, 100), 7, 30000),
 'beacon-frames.psd': ('a44d822f3290a0dc0beea47c93af3ceee99cc0c9e5633b2e49f1c75130474035', (160, 100), 7, 30000),
 'beacon-loop.gif': ('edc9c6ea495f7f113ca5ff4d40ac0740ecdc139651b5bb0f58382dcfedc8d707', (160, 100), 7, 30000),
 'beacon-preview.png': ('bf0ea73d323cfe7995e87f38685de8dfb70d7bc60565470e310d24f3eef26d4d', (160, 100), 7, 30000),
 'beacon-timing.csv': ('ca5b0eb7a20886522c48b9d900b5aac733ee99991b82146d4bba238a0c987526', (160, 100), 7, 30000),
 'guide-18.md': ('5f999062b0c9e569c9aa6cfba83c83949d35f847adff71c20373179125a06d19', (160, 100), 7, 30000)}

PACKS={'design-03/14': {'README.md': '3b1e7187c7ad53ab20fe74b97a3bb2d678e49ea3cebb545954448b1fc07f91dd',
                  'solution/exhibit-badges-starter.psd': '4eb23547afa256135be7ac18a614e0c916eb4294493cebf6bc0c579eb0ca4372',
                  'solution/exhibit-badges.psd': '92b14aa14777c460f2b501caa5d1e1e418d879cdda8d5091887d91e3581bfa1c',
                  'solution/exhibit-07.png': '73c301e4990339060940d3a3338bdcc2453d14a1b6351ae93c1a6c792208d12c',
                  'solution/exhibit-12.png': 'dc17de3df53ed0c2c72473368a74b4dd23128fed543aac5772008151962e374c',
                  'solution/guide-15.md': '62a0bea49f7399435faf76ab6f119a0c3ee5294688d56074f4c77e449f7c20f1'},
 'design-03/15': {'README.md': 'd07a4bb1ce76f6308e057400fa010b946d7eecb5e2fea03b106c2585d71cff4a',
                  'solution/day-night-starter.psd': '3c177f23a17bc9b72adb4149b7937fdc262360c65dc5becfe7652cf7bbef2da6',
                  'solution/day-night.psd': '4874f0ab787de8ddf27e0562c8225e5c4f54edfc7c543053727cc50b39f6ed18',
                  'solution/day-night-mask-on.png': '08d08902f589703523bb32896ff1a62bb446f2c3369442230d423ed695991db7',
                  'solution/day-night-mask-off.png': 'b95b850a8ddf8131e338eb3062e1e952bc7af1872911a7c7ebad2c2a9e338c71',
                  'solution/guide-16.md': '892bdabfe9eba36bbed2e34209394a785ac975367b1e6b2e32bad1cce52c969e'},
 'design-04/17': {'README.md': '368e179d3d7b60c3d43e6cf2549ad189a541b0bbe6253fc3c86f33a96a6d8514',
                  'solution/beacon-starter.psd': '8b08f95857e3f0ca3a04d0ff67492f205fcb8b497ef41e4dec0dc824cdaccf01',
                  'solution/beacon-frames.psd': 'a44d822f3290a0dc0beea47c93af3ceee99cc0c9e5633b2e49f1c75130474035',
                  'solution/beacon-loop.gif': 'edc9c6ea495f7f113ca5ff4d40ac0740ecdc139651b5bb0f58382dcfedc8d707',
                  'solution/beacon-preview.png': 'bf0ea73d323cfe7995e87f38685de8dfb70d7bc60565470e310d24f3eef26d4d',
                  'solution/beacon-timing.csv': 'ca5b0eb7a20886522c48b9d900b5aac733ee99991b82146d4bba238a0c987526',
                  'solution/guide-18.md': '5f999062b0c9e569c9aa6cfba83c83949d35f847adff71c20373179125a06d19'}}

def validate_asset(name,data,check_text):
    sha,(width,height),layers,psd_max=ASSETS[name]
    assert hashlib.sha256(data).hexdigest()==sha,name
    if name.endswith('.psd'):
        assert 1000<=len(data)<=psd_max
        assert struct.unpack_from('>4sH6sHIIHHII',data)==(
            b'8BPS',1,bytes(6),3,height,width,8,3,0,0)
        layer_block=int.from_bytes(data[34:38],'big')
        layer_info,count=struct.unpack_from('>Ih',data,38)
        assert count==layers and 6<layer_info<layer_block<len(data)-40
        assert data[38+layer_block:40+layer_block]==bytes((0,1))
    elif name.endswith('.png'):
        assert data.startswith(b'\x89PNG\r\n\x1a\n') and data[12:16]==b'IHDR' and len(data)<15000
        assert struct.unpack_from('>II5B',data,16)==(width,height,8,2,0,0,0)
    elif name.endswith('.gif'):
        assert data[:6]==b'GIF89a' and data[-1:]==b';' and len(data)<5000
        assert struct.unpack_from('<HH',data,6)==(width,height) and b'NETSCAPE2.0' in data
    else:
        assert name.endswith(('.md','.csv')) and len(data)<1500
        check_text(name,data)

def validate_archive(folder,z,check_text):
    pack=PACKS[folder]
    assert len(z.infolist())==len(pack) and set(z.namelist())==set(pack)
    for member,sha in pack.items():
        info=z.getinfo(member)
        assert 0<info.file_size<=370000 and info.flag_bits&1==0
        data=z.read(info)
        assert hashlib.sha256(data).hexdigest()==sha
        if member=='README.md':
            check_text(member,data)
        else:
            validate_asset(member.split('/',1)[1],data,check_text)

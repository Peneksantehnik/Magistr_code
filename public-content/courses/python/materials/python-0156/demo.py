import unicodedata
single = 'й'
combined = 'и\u0306'
assert single != combined and len(single)==1 and len(combined)==2
print(f'{len(single)} и {len(combined)}; равны: {single == combined}')
assert single == unicodedata.normalize('NFC',combined)
print('После NFC: равны')

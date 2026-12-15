def access(age):
    return age >= 14
assert not access(13)
assert access(14)
assert access(15)
print('OK')

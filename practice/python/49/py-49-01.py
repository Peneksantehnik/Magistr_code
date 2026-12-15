class Animal:

    def voice(self):
        return '?'

class Cat(Animal):

    def voice(self):
        return 'мяу'
print(Animal().voice(), Cat().voice())

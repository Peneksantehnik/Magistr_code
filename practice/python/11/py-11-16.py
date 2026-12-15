h = input()
images = h.count('<img ')
print(images - h.count(' alt="'), h.count(' alt=""'))

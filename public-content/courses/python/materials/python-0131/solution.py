import argparse,math,trimesh
p=argparse.ArgumentParser();p.add_argument('--height',type=float,default=1);a=p.parse_args()
if not 0<a.height<=10:p.error('Высота в пределах (0, 10]')
volumes=[]
for i,h in enumerate((a.height,2*a.height),1):
    mesh=trimesh.creation.box(extents=(2,3,h))
    assert mesh.is_watertight
    mesh.export(f'block-{i}.stl');volumes.append(float(mesh.volume))
assert math.isclose(volumes[1],2*volumes[0])
print('Объёмы:',*volumes)

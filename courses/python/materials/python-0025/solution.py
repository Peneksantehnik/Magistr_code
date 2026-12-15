from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
with TemporaryDirectory() as folder:
    root = Path(folder)
    for name, data in {'a.txt': b'lab', 'b.txt': b'lab', 'c.txt': b'xyz'}.items():
        (root / name).write_bytes(data)
    groups = {}
    for path in sorted(root.iterdir()):
        key = sha256(path.read_bytes()).hexdigest()
        if key not in groups:
            groups[key] = []
        groups[key].append(path.name)
    duplicates = [names for names in groups.values() if len(names) > 1]
    assert duplicates == [['a.txt', 'b.txt']]
    print(', '.join(duplicates[0]))

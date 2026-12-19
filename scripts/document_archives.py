"""Find project downloads that contain brief documents, not project sources."""
import json
from pathlib import Path
from zipfile import ZipFile

PACKS = Path('public-content/lesson-packs')
DOC_EXTENSIONS = {'.md', '.txt', '.pdf'}

def doc_only_paths():
    for manifest in sorted(PACKS.glob('*.json')):
        lessons = json.loads(manifest.read_text(encoding='utf-8'))['lessons']
        for lesson in lessons.values():
            for project in lesson.get('projects', []):
                for key in ('projectPath', 'starterPath'):
                    path = project.get(key, '')
                    if not path.endswith('.zip'):
                        continue
                    with ZipFile(PACKS.parent / path) as archive:
                        members = [Path(m.filename) for m in archive.infolist() if not m.is_dir()]
                    if members and all(m.suffix.lower() in DOC_EXTENSIONS for m in members):
                        yield path

if __name__ == '__main__':
    print(json.dumps(sorted(set(doc_only_paths())), ensure_ascii=False))

"""Find project downloads that contain brief documents, not project sources."""
import json
from pathlib import Path
from zipfile import ZipFile

PACKS = Path('public-content/lesson-packs')
DOC_EXTENSIONS = {'.md', '.txt', '.pdf'}

def document_kinds():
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
                        yield path, 'text-materials' if any(m.suffix.lower()=='.txt' and m.stem.casefold()!='readme' for m in members) else 'brief'

if __name__ == '__main__':
    print(json.dumps(dict(sorted(document_kinds())), ensure_ascii=False))

"""Read-only HTTP check. Never execute content returned by other sites."""
import concurrent.futures
import json
from pathlib import Path
import subprocess
from urllib.parse import urldefrag

materials = json.loads(Path('public-content/data/materials.json').read_text(encoding='utf8'))
links = {}
for m in materials:
    for field in ('demo', 'source'):
        if 'url' in m[field]:
            links.setdefault(urldefrag(m[field]['url']).url, set()).add(m['id'])

def check(url):
    result = subprocess.run(['curl', '-LsS', '--proto', '=https', '--max-time', '25',
                             '--max-filesize', '20000000', '-o', '/dev/null', '-w', '%{http_code}', url],
                            capture_output=True, text=True)
    return result.stdout, ','.join(sorted(links[url])), url

with concurrent.futures.ThreadPoolExecutor(5) as pool:
    for result in pool.map(check, links):
        print(*result, flush=True)

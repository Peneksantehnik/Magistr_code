"""Validate the web practice bundle without executing HTML."""
import json
import re
from html.parser import HTMLParser
from pathlib import PurePosixPath
from zipfile import ZipFile


class StaticHtml(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        assert tag not in {'script', 'iframe', 'object', 'embed', 'form', 'base', 'link', 'style'}, tag
        for key, value in attrs:
            assert not key.startswith('on'), key
            if key == 'id':
                assert value not in self.ids
                self.ids.add(value)
            if key in {'href', 'src'}:
                assert re.fullmatch(r'#[a-z]+|(?:images/)?[a-z][a-z.-]*\.(?:html|svg)', value), value
                self.links.append(value)


def validate_web_practice(manifest, lessons, public, pack_file, check_text, counts, archives):
    public.add(manifest)
    raw = json.loads(manifest.read_text(encoding='utf-8'))
    assert set(raw) == {'lessons'}
    groups = raw['lessons']
    assert list(groups) == [f'web-development-lesson-{i}' for i in range(1, 6)]
    for i, (lesson_id, pack) in enumerate(groups.items(), 1):
        assert lesson_id in lessons and set(pack) == {'tasks'}
        task = pack['tasks']
        fields = {'taskTitle', 'taskPath', 'solutionPath', 'intro', 'exercises'}
        assert set(task) == fields | ({'assetsPath', 'assetsLabel'} if i == 5 else set())
        assert task['taskTitle'] == 'Практические задания'
        stem = f'lesson-packs/web-01/{i}/'
        assert (task['taskPath'], task['solutionPath']) == (stem+'tasks.md', stem+'tasks-solutions.zip')
        worksheet = pack_file(task['taskPath'], '.md').read_text(encoding='utf-8')
        exercises = task['exercises']
        assert len(exercises) == 8
        solution_file = pack_file(task['solutionPath'], '.zip')
        archives.add(solution_file)
        with ZipFile(solution_file) as z:
            names = z.namelist()
            assert len(names) == len(set(names)) and z.testzip() is None
            expected = {'README.md'}
            for j, exercise in enumerate(exercises, 1):
                title, body, solution, lang = (exercise[k] for k in ('title','body','solution','solutionLanguage'))
                assert len(exercise) == 4 and title.startswith(f'{j:02}. ')
                assert f'### {title}\n\n{body}' in worksheet and '**Проверка:**' in body
                assert solution.strip() and solution.strip() not in worksheet
                prefix = f'{j:02}/'
                if i == 3:
                    assert lang == 'plaintext'
                    name = prefix+'solution.md'
                    expected.add(name)
                    assert solution in z.read(name).decode('utf-8')
                    expected.add('figma-reference.svg')
                    continue
                assert lang == 'xml'
                html = [prefix+'index.html']
                if i == 1 and j == 8: html.append(prefix+'evening.html')
                if i == 5 and j == 2: html.append(prefix+'gallery.html')
                if i == 5 and j >= 5: expected.add(prefix+'images/sign.svg')
                expected.update(html)
                for n in html:
                    page = z.read(n).decode('utf-8')
                    assert page.startswith('<!doctype html>') and page in solution
                    parser = StaticHtml()
                    parser.feed(page)
                    for link in parser.links:
                        assert (link[1:] in parser.ids if link.startswith('#') else prefix+link in names), (n,link)
            assert set(names) == expected
            for n in names:
                file = PurePosixPath(n)
                assert not file.is_absolute() and '..' not in file.parts
                check_text(n,z.read(n))
            if i == 5:
                assert task['assetsPath'] == stem+'assets.zip' and task['assetsLabel'] == 'Скачать учебные файлы'
                asset_file = pack_file(task['assetsPath'], '.zip')
                archives.add(asset_file)
                with ZipFile(asset_file) as assets:
                    assert assets.testzip() is None and assets.namelist() == ['images/sign.svg']
                    for j in range(5,9):
                        assert assets.read('images/sign.svg') == z.read(f'{j:02}/images/sign.svg')
        counts['lessons'] += 1
        counts['exercises'] += len(exercises)

"""Validate the web practice bundle without executing HTML."""
import json
import posixpath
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
                assert re.fullmatch(r'(?:(?:\.\./)?(?:images/|pages/)?[a-z][a-z.-]*\.(?:html|svg))?(?:#[a-z]+)?', value), value
                self.links.append(value)


def validate_web_practice(manifest, lessons, public, pack_file, check_text, counts, archives):
    public.add(manifest)
    raw = json.loads(manifest.read_text(encoding='utf-8'))
    assert set(raw) == {'lessons'}
    groups = raw['lessons']
    assert list(groups) == [f'web-development-lesson-{i}' for i in range(1, 6)]
    for i, (lesson_id, pack) in enumerate(groups.items(), 1):
        assert lesson_id in lessons and set(pack) == {'tasks', 'extra', 'projects'}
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
        validate_supplements(pack, stem, i, pack_file, check_text, counts, archives)
        counts['lessons'] += 1
        counts['exercises'] += len(exercises)


def load_answers(archive_file, archives, check_text):
    archives.add(archive_file)
    with ZipFile(archive_file) as z:
        names = z.namelist()
        assert 'README.md' in names and len(names) == len(set(names)) and z.testzip() is None
        answers = {}
        parsed = {}
        for n in names:
            path = PurePosixPath(n)
            assert not path.is_absolute() and '..' not in path.parts and '\\' not in n
            assert path.suffix in {'.md', '.html', '.svg'}
            data = z.read(n)
            check_text(n, data)
            answers[n] = data.decode('utf-8')
            if n.endswith('.html'):
                assert answers[n].startswith('<!doctype html>')
                parser = StaticHtml()
                parser.feed(answers[n])
                parsed[n] = parser
        for n, parser in parsed.items():
            for href in parser.links:
                relative, sep, fragment = href.partition('#')
                dest = posixpath.normpath(posixpath.join(posixpath.dirname(n),relative)) if relative else n
                assert dest in answers and (not sep or fragment in parsed[dest].ids), (n, href)
        return answers


def validate_supplements(pack, stem, i, pack_file, check_text, counts, archives):
    extra = pack['extra']
    assert set(extra) == {'taskTitle','taskPath','solutionPath','exercises'}
    assert extra['taskTitle'] == 'Дополнительные задания'
    assert (extra['taskPath'],extra['solutionPath']) == (stem+'extras.md',stem+'extras-solutions.zip')
    worksheet = pack_file(extra['taskPath'], '.md').read_text(encoding='utf-8')
    solutions = load_answers(pack_file(extra['solutionPath'], '.zip'),archives,check_text)
    assert len(extra['exercises']) == 4
    for j,row in enumerate(extra['exercises'],1):
        assert set(row) == {'title','body','solution','solutionLanguage'}
        assert row['title'].startswith(f'{j:02}. ')
        assert f"### {row['title']}\n\n{row['body']}" in worksheet and '**Самопроверка:**' in row['body']
        assert row['solution'].strip() and row['solution'].strip() not in worksheet
        assert row['solutionLanguage'] == ('plaintext' if i == 3 else 'xml')
        prefix = f'{j:02}/'
        if i == 3:
            assert row['solution'] in solutions[prefix+'Решение.md']
        else:
            assert prefix+'index.html' in solutions
            assert all(code in row['solution'] for filename, code in solutions.items()
                       if filename.startswith(prefix) and filename.endswith('.html'))
    assert len(pack['projects']) == 1
    project, = pack['projects']
    assert set(project) == {'title','body','taskPath','projectPath','solution','solutionLanguage'}
    assert (project['taskPath'],project['projectPath']) == (stem+'project.md',stem+'project-solutions.zip')
    assert project['solutionLanguage'] == ('plaintext' if i == 3 else 'xml')
    worksheet = pack_file(project['taskPath'],'.md').read_text(encoding='utf-8')
    assert worksheet == f"# {project['title']}\n\n{project['body']}\n"
    answers = load_answers(pack_file(project['projectPath'],'.zip'),archives,check_text)
    assert project['solution'].strip() and project['solution'].strip() not in worksheet
    if i == 3:
        assert project['solution'] in answers['README.md'] and len([n for n in answers if n.endswith('.svg')]) == 2
    else:
        assert 'index.html' in answers
        assert all(code in project['solution'] for n,code in answers.items() if n.endswith('.html'))
    counts['exercises'] += len(extra['exercises'])
    counts['projects'] += 1

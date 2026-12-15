# Магистр Кода · Библиотека материалов

Статический сайт v1.1 для преподавателей. В первом курсе Python 14+ используются данные библиотеки v1.1. Постоянный адрес имеет вид `#/material/python/fair-split`. При размещении в папке репозитория пути остаются относительными.

## Локальный запуск

Нужны Node.js 24, npm и Python 3.12. Команды выполняются в корне проекта.

```sh
npm ci
npm run build
npm start
```

Откройте [localhost:3000](http://localhost:3000/). Команда запуска обслуживает только `dist/`. Любой другой статический сервер с HTTPS также подойдёт. Для буфера обмена и проверки SHA-256 нужен защищённый контекст, включая localhost. Открытие index.html через file:// не поддерживается.

## Обновление

1. Отредактируйте материалы в `public-content/`, задачи в `practice/` или код в `src/`. Сборка создаёт `dist/` заново.
2. Выполните `npm run build` и проверьте изменённые страницы. Перед отправкой проверьте `git diff --cached --stat`.
3. Отправьте коммит в `main`. [GitHub Actions](https://github.com/Peneksantehnik/Magistr_code/actions/workflows/pages.yml) проверит материалы и интерфейс, перенесёт успешную сборку в `gh-pages` и запросит сборку Pages. Последний шаг сверяет версию и каталог на [открытом сайте](https://peneksantehnik.github.io/Magistr_code/).

В этом репозитории выбран источник **Settings → Pages → Deploy from a branch → gh-pages → / (root)**. Редактируйте исходники только в `main`. Ветка `gh-pages` содержит сгенерированные файлы. Для повторного запуска откройте Actions → Check and publish library → Run workflow.

## Организация данных

Четыре массива UTF-8 JSON находятся в `public-content/data/`. Пути файлов задаются от `public-content/`, без начального слеша. Связи задаются по ID. Сохраняйте старые ID и slug.

- **Новый материал.** Возьмите запись соответствующего типа из `materials.json`. Назначьте уникальный ID вида `course-0001`, slug внутри курса и courseId. Укажите lessonIds, earliestLessonId из этого списка, categoryIds, тип, продолжительность, уровень 1–5, аудиторию и знания. Ссылка на внешний ресурс получает demo.url, ограничения доступа и лицензию link-only. Для собственной задачи добавьте файлы в `courses/<courseId>/materials/<id>/`, перечислите taskPath, solutionPaths, instructionsPath, downloadFiles и превью. Не добавляйте решение в task.md. Код и данные в project.zip должны совпадать с файлами рядом, а README.md с instructions.md. Добавьте применимый тест в `tests/solutions.py`.
- **Новый курс.** В `courses.json` добавьте id, slug, title, minAge, locale и contentVersion. Необязательные расширения схемы — description, accent в формате #RRGGBB и icon с локальным путём. В `lessons.json` и `categories.json` присвойте строкам уникальные ID, courseId и sortOrder. Уроку задайте displayNumber и статус confirmed, provisional или enrichment. Добавьте реальные материалы. Пустые разделы скрываются. Для нового типа или языка подсветки дополните словарь в `src/model.js` и `src/components/render.js`. Превью поддерживает text, image, audio и video.
- **Демо.** Разрешены только вручную просмотренные автономные demo.py без input, доступа к сети и файлам пользователя. В записи Pyodide задайте entryPolicy trusted-catalog-only. Не запускайте тест кандидатов до просмотра исходников. Для изменённого демо сначала уберите старый хеш из `src/runner/approved.json`. Выполните `npm run validate`, `node scripts/build.mjs --test-demos` и `CANDIDATES=1 npx playwright test demos` в POSIX-терминале. После проверки результата добавьте SHA-256 файла в approved.json по ID, например через `sha256sum путь/к/demo.py`. Убедитесь, что `npm test` проходит на чистой сборке. Без хеша остаются локальный запуск и превью. Не размещайте тестовую сборку. При смене версии Pyodide повторите проверку всех демонстраций.

## Практика по урокам

[Урок о цикле while](https://peneksantehnik.github.io/Magistr_code/#/lesson/python/python-lesson-13) открывается на вкладке «Задания»: условия и решения скачиваются напрямую. Дополнительные задания, проекты и ресурсы показываются только при наличии. [Прямая ссылка на задачу](https://peneksantehnik.github.io/Magistr_code/#/lesson/python/python-lesson-13/py-13-09) включает постоянный ID последним сегментом. Каталог сохраняет фильтры в URL. Мини-проекты и материалы категорий с `lessonSection: projects` попадают на вкладку «Проекты»; остальные дополнительные материалы — на вкладку «Ресурсы».

1. Добавьте запись в `practice/<courseId>/<тема>.json`. Файл содержит `courseId`, `lessonId` и массив `tasks`. Имя файла влияет на адреса скачивания. Сохраняйте его, а также существующие ID.
2. Укажите уникальный `id`, `title`, `statement`, `minutes` и список `knowledge`. Уровни `level` от 1 до 3 соответствуют простым, средним и самостоятельным заданиям. Уровень 4 предназначен для сильных учеников. Для подтверждённых тем Python проверяется минимум 5 + 5 + 5 + 10.
3. В `solution` хранится исходный текст программы. Для `mode: console` задайте `cases` со строками `input` и `output`. Первая пара служит примером на сайте. Остальные проверяют границы и альтернативные ветви. Для `turtle` и `local` укажите наблюдаемый `expected` и добавьте сценарий в `tests/visual.py`. Графика требует локального запуска.
4. `scripts/practice.py` формирует поисковый индекс, индивидуальные Markdown и Python, подборки условий и ZIP с решениями. Все четыре варианта скачивания производятся из той же записи. Править `dist/` вручную не нужно.
5. Для включения новой консольной программы сначала проверьте код, выполните `node scripts/build.mjs --test-demos`, `python3 tests/practice.py` и `CANDIDATES=1 npx playwright test tests/practice.spec.js`. Проверьте ввод и результат. Добавьте SHA-256 прошедшего проверку файла `dist/practice/<courseId>/<тема>/<id>.py` в `src/runner/practice.json`. При изменении кода удалите старый хеш и повторите проверку. В публикацию попадает только обычная сборка.

В `src/runner/inputs.json` находятся подсказки и готовые последовательности ввода для отдельных существующих проектов. Для их запуска требуется также хеш оригинального решения в `src/runner/interactive.json`. Ввод задаётся перед запуском. Рабочий поток получает ID и текстовые данные, проверяет SHA-256 и запускает доверенную программу в новом пространстве имён. Лимиты составляют 8 секунд на выполнение, 12 000 символов вывода и 8000 символов ввода. Прерывание завершает поток. Готовая среда может использоваться повторно при переходе между задачами.

## Проверки

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r tests/requirements.txt
npm run build
npm run solutions
python3 tests/practice.py
npx playwright install chromium
npm test
```

В Linux с Xvfb дополнительно выполните `xvfb-run -a python3 tests/tk.py` и `xvfb-run -a python3 tests/visual.py`. Для системного Chromium можно задать `CHROMIUM_PATH=/usr/bin/chromium`. Отдельная проверка внешних страниц запускается через `python3 scripts/links.py` и требует curl. Код HTTP не подтверждает язык, тарифы и региональную доступность.

`src/components/` содержит экраны и безопасный рендеринг Markdown, `src/styles/` — стили, `src/runner/` — Worker и его контроллер. Сайт не предоставляет произвольный редактор. Реестр SHA-256 служит допуском проверенных файлов. Worker не обеспечивает изоляцию недоверенного кода. Все решения общедоступны.

## Права

Условия на материалы и атрибуция изображения из Matplotlib находятся в `public-content/licenses/`. Ссылки ведут на сайты правообладателей. Официальная [эмблема Python](https://www.python.org/community/logos/) принадлежит Python Software Foundation и обозначает язык курса. Зависимости закреплены в package-lock.json. В сборку включены лицензии из `licenses/` и пакетов npm. Исходники [Pyodide 314.0.8](https://github.com/pyodide/pyodide/tree/314.0.8) доступны на условиях MPL 2.0. Исходники [CPython 3.14.2](https://github.com/python/cpython/tree/v3.14.2) распространяются на условиях PSF. Весь рантайм загружается с сайта только по нажатию кнопки.

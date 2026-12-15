# Магистр Кода · Библиотека материалов

Статический сайт v1.0 для преподавателей. В первом курсе Python 14+ используются данные библиотеки v1.1. Постоянный адрес имеет вид `#/material/python/fair-split`. При размещении в папке репозитория пути остаются относительными.

## Локальный запуск

Нужны Node.js 24, npm и Python 3.12. Команды выполняются в корне проекта.

```sh
npm ci
npm run build
npm start
```

Откройте [localhost:3000](http://localhost:3000/). Команда запуска обслуживает только `dist/`. Любой другой статический сервер с HTTPS также подойдёт. Для буфера обмена и проверки SHA-256 нужен защищённый контекст, включая localhost. Открытие index.html через file:// не поддерживается.

## Обновление

1. Отредактируйте файлы в `public-content/` или код в `src/`. Сборка создаёт `dist/` заново.
2. Выполните `npm run build` и проверьте изменённые страницы. Перед отправкой проверьте `git diff --cached --stat`.
3. Отправьте коммит в `main`. GitHub Actions запустит проверки и опубликует только успешную сборку. В настройках репозитория выберите **Settings → Pages → Build and deployment → Source → GitHub Actions**. Для повторного запуска откройте Actions → Check and publish library → Run workflow.

При первой настройке создайте пустой открытый репозиторий в личном аккаунте, подключите его через `git remote add origin https://github.com/OWNER/magistr-code-library.git`, заменив OWNER на свой логин, и выполните `git push -u origin main`. Если код уже отправлен до включения Pages, повторно запустите workflow. Успешный шаг deploy-pages возвращает публичный адрес.

## Организация данных

Четыре массива UTF-8 JSON находятся в `public-content/data/`. Пути файлов задаются от `public-content/`, без начального слеша. Связи задаются по ID. Сохраняйте старые ID и slug.

- **Новый материал.** Возьмите запись соответствующего типа из `materials.json`. Назначьте уникальный ID вида `course-0001`, slug внутри курса и courseId. Укажите lessonIds, earliestLessonId из этого списка, categoryIds, тип, продолжительность, уровень 1–5, аудиторию и знания. Ссылка на внешний ресурс получает demo.url, ограничения доступа и лицензию link-only. Для собственной задачи добавьте файлы в `courses/<courseId>/materials/<id>/`, перечислите taskPath, solutionPaths, instructionsPath, downloadFiles и превью. Не добавляйте решение в task.md. Код и данные в project.zip должны совпадать с файлами рядом, а README.md с instructions.md. Добавьте применимый тест в `tests/solutions.py`.
- **Новый курс.** В `courses.json` добавьте id, slug, title, minAge, locale и contentVersion. Необязательные расширения схемы — description, accent в формате #RRGGBB и icon с локальным путём. В `lessons.json` и `categories.json` присвойте строкам уникальные ID, courseId и sortOrder. Уроку задайте displayNumber и статус confirmed, provisional или enrichment. Добавьте реальные материалы. Пустые разделы скрываются. Для нового типа или языка подсветки дополните словарь в `src/model.js` и `src/components/render.js`. Превью поддерживает text, image, audio и video.
- **Демо.** Разрешены только вручную просмотренные автономные demo.py без input, доступа к сети и файлам пользователя. В записи Pyodide задайте entryPolicy trusted-catalog-only. Не запускайте тест кандидатов до просмотра исходников. Для изменённого демо сначала уберите старый хеш из `src/runner/approved.json`. Выполните `npm run validate`, `node scripts/build.mjs --test-demos` и `CANDIDATES=1 npx playwright test demos` в POSIX-терминале. После проверки результата добавьте SHA-256 файла в approved.json по ID, например через `sha256sum путь/к/demo.py`. Убедитесь, что `npm test` проходит на чистой сборке. Без хеша остаются локальный запуск и превью. Не размещайте тестовую сборку. При смене версии Pyodide повторите проверку всех демонстраций.

## Проверки

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r tests/requirements.txt
npm run solutions
npx playwright install chromium
npm test
```

В Linux с Xvfb дополнительно выполните `xvfb-run -a python3 tests/tk.py`. Для системного Chromium можно задать `CHROMIUM_PATH=/usr/bin/chromium`. Отдельная проверка внешних страниц запускается через `python3 scripts/links.py` и требует curl. Код HTTP не подтверждает язык, тарифы и региональную доступность.

`src/components/` содержит экраны и безопасный рендеринг Markdown, `src/styles/` — стили, `src/runner/` — Worker и его контроллер. Сайт не предоставляет произвольный редактор. Реестр SHA-256 служит допуском проверенных файлов. Worker не обеспечивает изоляцию недоверенного кода. Все решения общедоступны.

## Права

Условия на материалы и атрибуция изображения из Matplotlib находятся в `public-content/licenses/`. Ссылки ведут на сайты правообладателей. Официальная [эмблема Python](https://www.python.org/community/logos/) принадлежит Python Software Foundation и обозначает язык курса. Зависимости закреплены в package-lock.json. В сборку включены лицензии из `licenses/` и пакетов npm. Исходники [Pyodide 314.0.8](https://github.com/pyodide/pyodide/tree/314.0.8) доступны на условиях MPL 2.0. Исходники [CPython 3.14.2](https://github.com/python/cpython/tree/v3.14.2) распространяются на условиях PSF. Весь рантайм загружается с сайта только по нажатию кнопки.

import {test,expect} from '@playwright/test'
import {readFileSync,readdirSync} from 'node:fs'
import config from '../src/sheet-config.json' with {type:'json'}

const pack=JSON.parse(readFileSync('public-content/lesson-packs/block-01.json','utf8')).lessons
const lesson=(id,section='tasks')=>'./#/course/python/lesson/python-lesson-'+id+'?section='+section
const headers='Курс,Урок,Раздел,Название,Ссылка на материал,Ссылка на решение'
const mock=(page,...rows)=>page.route(config.csv,r=>r.fulfill({
  headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:[headers,...rows].join('\n')
}))
const tabs=page=>page.getByRole('navigation',{name:'Материалы урока'})
const disclosure=(page,key)=>page.locator(`[data-lesson-disclosure="group-${key}"]`)

test('All blocks put all authored exercises and downloads in the intended lessons',async({page})=>{
  await mock(page)
  const dir='public-content/lesson-packs'
  const all=Object.assign({},...readdirSync(dir).filter(n=>/^block-\d+\.json$/.test(n)).map(n=>JSON.parse(readFileSync(dir+'/'+n,'utf8')).lessons))
  for(const [lessonId,{tasks,extra,projects,check}] of Object.entries(all)){
    await page.goto(lesson(encodeURIComponent(lessonId.slice('python-lesson-'.length))))
    if(!tasks&&!extra){
      await expect(page.getByRole('region',{name:'Мини-проекты'}).locator('.practice-card>summary')).toHaveCount(projects.length)
      await expect(page.locator('.practice-group')).toHaveCount(0)
      continue
    }
    const group=page.getByRole('region',{name:'Практические задания'})
    await expect(group.locator('.practice-card[data-lesson-disclosure]>summary')).toHaveCount(tasks.exercises.length+(check?1:0))
    await expect(group.getByRole('link',{name:'Скачать все задания'})).toHaveAttribute('href',tasks.taskPath)
    if(tasks.solutionPath)await expect(group.getByRole('link',{name:'Скачать решения'})).toHaveAttribute('href',tasks.solutionPath)
    await expect(tabs(page).getByRole('link',{name:'Практика',exact:true})).toHaveAttribute('aria-current','page')
    await disclosure(page,'extra').locator(':scope>summary').click()
    await expect(page.getByRole('region',{name:'Дополнительные задания'}).locator('.practice-card[data-lesson-disclosure]>summary')).toHaveCount(extra.exercises.length)
    await disclosure(page,'projects').locator(':scope>summary').click()
    await expect(page.getByRole('region',{name:'Мини-проекты'}).locator('.practice-card>summary')).toHaveCount(projects.length)
  }
})

test('Collapsed groups, a single open task, Python solution and ZIP on a phone',async({page})=>{
  await mock(page)
  await page.setViewportSize({width:360,height:800})
  await page.goto(lesson('3','practice'))
  await expect(page.locator('.practice-group[open]')).toHaveCount(0)
  await disclosure(page,'tasks').locator(':scope>summary').click()
  const group=page.getByRole('region',{name:'Практические задания'})
  const rows=group.locator('.practice-card')
  const opened=rows.nth(4)
  await opened.locator(':scope>summary').click()
  await expect(opened.locator('.markdown')).toContainText('3 1')
  await expect(opened.locator('.markdown')).toBeVisible()
  await expect(rows.first().locator('.markdown')).toBeHidden()
  const answer=opened.locator('.practice-answer')
  await expect(answer.locator('code')).toBeHidden()
  await answer.locator(':scope>summary').click()
  await expect(answer.locator('code')).toHaveText(pack['python-lesson-3'].tasks.exercises[4].solution)
  await expect(answer.locator('code .hljs-built_in').first()).toBeVisible()
  await answer.locator(':scope>summary').click()
  await expect(answer.locator('code')).toBeHidden()
  await rows.first().locator(':scope>summary').click()
  await expect(opened.locator('.markdown')).toBeHidden()
  await expect(rows.first().locator('.markdown')).toBeVisible()
  const [download]=await Promise.all([page.waitForEvent('download'),group.getByRole('link',{name:'Скачать решения'}).click()])
  const filename=pack['python-lesson-3'].tasks.solutionPath
  expect(readFileSync(await download.path()).equals(readFileSync('public-content/'+filename))).toBe(true)
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(360)
})

test('Projects and no extra Drive copies in the lesson',async({page})=>{
  await mock(page,
    'Python,3,Задания,Практические задания,https://example.test/duplicate,',
    'Python,3,Задания,Ещё материал,https://example.test/separate,',
    'Python,3,Проекты,Планировщик видеопамяти,https://example.test/duplicate-project,'
  )
  await page.goto(lesson('3'))
  await expect(page.locator('.sheet-list').getByText('Ещё материал')).toBeVisible()
  await expect(page.locator('.sheet-list').getByText('Практические задания')).toHaveCount(0)
  await disclosure(page,'projects').locator(':scope>summary').click()
  const project=page.getByRole('region',{name:'Мини-проекты'})
  await project.locator('.practice-card>summary',{hasText:'Планировщик видеопамяти'}).click()
  await expect(project.locator('.markdown')).toContainText('1200')
  await project.locator('.practice-answer>summary').click()
  await expect(project.locator('code.language-python')).toHaveText(pack['python-lesson-3'].projects[0].solution)
  await expect(project.getByRole('link',{name:'Скачать проект'})).toHaveAttribute('href',pack['python-lesson-3'].projects[0].projectPath)
  await expect(page.locator('.sheet-list').getByText('Планировщик видеопамяти')).toHaveCount(0)
})

test('Removed lesson stays out of course, catalog and public downloads even with old Sheet rows',async({page,request})=>{
  await mock(page,'Python,01.2,Задания,Упражнение слепой печати,https://example.test/removed,')
  await page.goto('./#/course/python')
  await expect(page.getByRole('link',{name:/Слепая печать/i})).toHaveCount(0)
  await page.goto('./#/catalog?q='+encodeURIComponent('Упражнение слепой печати'))
  await expect(page.locator('.sheet-card')).toHaveCount(0)
  await page.goto(lesson('1-2'))
  await expect(page.getByRole('heading',{name:'Страница не найдена'})).toBeVisible()
  expect((await request.get('lesson-packs/block-01/1-2/tasks.md')).status()).toBe(404)
  expect(pack['python-lesson-1-2']).toBeUndefined()
})

test('Missing lesson packs do not hide existing resources',async({page})=>{
  await mock(page,'Python,3,Задания,Резервная ссылка,https://example.test/fallback,')
  await page.route(url=>url.pathname.endsWith('/lesson-packs/block-01.json'),r=>r.abort())
  await page.goto(lesson('3'))
  await expect(page.locator('.sheet-list').getByText('Резервная ссылка')).toBeVisible()
  await expect(page.locator('.practice-pack')).toHaveCount(0)
})

test('Legacy section routes highlight the right tab, open only the requested group',async({page})=>{
  await mock(page)
  for(const key of ['tasks','extra','projects']){
    await page.goto(lesson('3',key))
    await expect(tabs(page).getByRole('link',{name:'Практика',exact:true})).toHaveAttribute('aria-current','page')
    await expect(disclosure(page,key)).toHaveAttribute('open','')
    await expect(page.locator('.practice-group[open]')).toHaveCount(1)
  }
  await page.goto(lesson('2','resources'))
  await expect(tabs(page).getByRole('link',{name:'Доп. материалы',exact:true})).toHaveAttribute('aria-current','page')
  await expect(page.locator('.practice-group')).toHaveCount(0)
})

test('Second-block Turtle preview renders as a real local image and code is optional',async({page})=>{
  await mock(page)
  await page.goto(lesson('5'))
  const group=page.getByRole('region',{name:'Практические задания'})
  const seeded=group.locator('.practice-card').filter({has:page.locator('img.practice-preview')})
  await expect(seeded).not.toHaveCount(0)
  const card=seeded.first()
  await card.locator(':scope>summary').click()
  const preview=card.getByRole('img',{name:/Пример результата/})
  await expect(preview).toBeVisible()
  await expect.poll(()=>preview.evaluate(img=>img.complete&&img.naturalWidth>0)).toBe(true)
  await expect(preview).toHaveAttribute('src',/^lesson-packs\/block-02\//)
  await expect(card.locator('.practice-answer code')).toBeHidden()
  await card.getByText('Показать решение',{exact:true}).click()
  await expect(card.locator('.practice-answer code')).toBeVisible()
})

test('Unbundled worksheet rows do not acquire an inline solution',async({page})=>{
  await mock(page,'Python,3,Задания,Внешний лист,https://example.test/task,https://example.test/answer')
  await page.goto(lesson('3'))
  const row=page.locator('.sheet-list li').filter({hasText:'Внешний лист'})
  await expect(row.getByRole('link',{name:'Открыть решение'})).toHaveAttribute('href','https://example.test/answer')
  await expect(row.getByText('Показать решение',{exact:true})).toHaveCount(0)
})

test('Web scraping lesson supplies downloads, local fixtures and exact code',async({page,request})=>{
  await mock(page,'Python,11,Задания,Учебные HTML,https://example.test/duplicate,')
  await page.goto(lesson('11'))
  const group=page.getByRole('region',{name:'Практические задания'})
  await group.getByText('Как начать',{exact:true}).click()
  await expect(group.getByText(/доступ к сети при выполнении не нужен/)).toBeVisible()
  const path=await group.getByRole('link',{name:'Скачать учебные HTML'}).getAttribute('href')
  expect((await request.get(path)).ok()).toBe(true)
  const card=group.locator('.practice-card[data-lesson-disclosure]').first()
  await expect(card.locator(':scope>summary')).toHaveText('01. Название события')
  await card.locator(':scope>summary').click()
  await card.locator('.practice-answer>summary').click()
  await expect(group.locator('.practice-answer[open] code')).toContainText('BeautifulSoup')
  await expect(page.locator('.sheet-list').getByText('Учебные HTML',{exact:true})).toHaveCount(0)
})

test('Block 04 shows Git Bash solutions and original GUI previews',async({page,request})=>{
  await mock(page)
  await page.goto(lesson('18'))
  let group=page.getByRole('region',{name:'Практические задания'})
  let card=group.locator('.practice-card[data-lesson-disclosure]').first()
  await card.locator(':scope>summary').click()
  await card.locator('.practice-answer>summary').click()
  await expect(card.locator('code.language-bash')).toContainText('git init')
  await page.goto(lesson('21'))
  group=page.getByRole('region',{name:'Практические задания'})
  card=group.locator('.practice-card[data-lesson-disclosure]').first()
  await card.locator(':scope>summary').click()
  const img=card.getByRole('img',{name:/Пример результата/})
  await expect.poll(()=>img.evaluate(image=>image.complete&&image.naturalWidth>0)).toBe(true)
  const files=await group.getByRole('link',{name:'Скачать изображения'}).getAttribute('href')
  expect((await request.get(files)).ok()).toBe(true)
})

test('Block 05 shows shared exercise instructions, Python code and three projects',async({page,request})=>{
  await mock(page)
  await page.goto(lesson('29'))
  const group=page.getByRole('region',{name:'Практические задания'})
  await group.getByText('Как начать',{exact:true}).click()
  await expect(group.getByText(/реализуй функцию/)).toBeVisible()
  const card=group.locator('.practice-card[data-lesson-disclosure]').first()
  await card.locator(':scope>summary').click()
  await card.locator('.practice-answer>summary').click()
  await expect(card.locator('.practice-answer code.language-python')).toContainText('def solve')
  await disclosure(page,'projects').locator(':scope>summary').click()
  const projects=page.getByRole('region',{name:'Мини-проекты'})
  const rows=projects.locator('.practice-card')
  await expect(rows).toHaveCount(3)
  await rows.first().locator(':scope>summary').click()
  const path=await rows.first().getByRole('link',{name:'Скачать проект'}).getAttribute('href')
  expect((await request.get(path)).ok()).toBe(true)
})

test('Block 06 offers starter files and original GIFs without auto-motion when reduced',async({page,request})=>{
  await mock(page,'Python,30,Задания,Исходные учебные файлы,https://example.test/duplicate,')
  await page.goto(lesson('30'))
  let group=page.getByRole('region',{name:'Практические задания'})
  const fixtures=await group.getByRole('link',{name:'Скачать учебные файлы'}).getAttribute('href')
  expect((await request.get(fixtures)).ok()).toBe(true)
  let card=group.locator('.practice-card[data-lesson-disclosure]').first()
  await card.locator(':scope>summary').click()
  await card.locator('.practice-answer>summary').click()
  await expect(card.locator('.practice-answer code')).toContainText('studio.txt')
  await expect(page.locator('.sheet-list').getByText('Исходные учебные файлы')).toHaveCount(0)
  await page.goto(lesson('34'))
  group=page.getByRole('region',{name:'Практические задания'})
  card=group.locator('.practice-card[data-lesson-disclosure]').first()
  await card.locator(':scope>summary').click()
  const img=card.getByRole('img',{name:/Пример результата/})
  await expect.poll(()=>img.evaluate(image=>image.complete&&image.naturalWidth>0)).toBe(true)
  await page.emulateMedia({reducedMotion:'reduce'})
  await page.reload()
  await card.locator(':scope>summary').click()
  await expect(card.getByRole('img')).toHaveCount(0)
  const gif=await card.getByRole('link',{name:'Скачать GIF'}).getAttribute('href')
  expect((await request.get(gif)).ok()).toBe(true)
})

test('Block 07 provides separate starters, solutions and result previews',async({page,request})=>{
  await mock(page,'Python,37,Задания,Стартовый комплект,https://example.test/duplicate,')
  await page.goto(lesson('37'))
  const group=page.getByRole('region',{name:'Практические задания'})
  const starter=await group.getByRole('link',{name:'Скачать стартовый комплект'}).getAttribute('href')
  expect((await request.get(starter)).ok()).toBe(true)
  const card=group.locator('.practice-card[data-lesson-disclosure]').first()
  await card.locator(':scope>summary').click()
  const img=card.getByRole('img',{name:/Пример результата/})
  await expect.poll(()=>img.evaluate(image=>image.complete&&image.naturalWidth>0)).toBe(true)
  await card.locator('.practice-answer>summary').click()
  await expect(card.locator('.practice-answer code')).toContainText('def solve')
  await expect(page.locator('.sheet-list').getByText('Стартовый комплект')).toHaveCount(0)
  await disclosure(page,'projects').locator(':scope>summary').click()
  const project=page.getByRole('region',{name:'Мини-проекты'}).locator('.practice-card').first()
  await project.locator(':scope>summary').click()
  const links=project.getByRole('link',{name:/Скачать (проект|стартовый комплект)/})
  await expect(links).toHaveCount(2)
  for(const a of await links.all()) expect((await request.get(await a.getAttribute('href'))).ok()).toBe(true)
})

test('Block 08 supplies synthetic datasets and graph previews',async({page,request})=>{
  await mock(page,'Python,45,Задания,Учебные данные,https://example.test/duplicate,')
  await page.goto(lesson('45'))
  const group=page.getByRole('region',{name:'Практические задания'})
  const data=await group.getByRole('link',{name:'Скачать учебные данные'}).getAttribute('href')
  expect((await request.get(data)).ok()).toBe(true)
  const card=group.locator('.practice-card[data-lesson-disclosure]').filter({hasText:'08. График посещаемости площадок'})
  await card.locator(':scope>summary').click()
  const img=card.getByRole('img',{name:/Пример результата/})
  await expect.poll(()=>img.evaluate(image=>image.complete&&image.naturalWidth>0)).toBe(true)
  await expect(page.locator('.sheet-list').getByText('Учебные данные')).toHaveCount(0)
  await disclosure(page,'projects').locator(':scope>summary').click()
  const projects=page.getByRole('region',{name:'Мини-проекты'})
  const rows=projects.locator('.practice-card')
  await expect(rows).toHaveCount(2)
  await rows.first().locator(':scope>summary').click()
  const starter=await rows.first().getByRole('link',{name:'Скачать стартовый комплект'}).getAttribute('href')
  expect((await request.get(starter)).ok()).toBe(true)
})

test('Lesson 15 opens only simulations with current downloads; stale Sheet rows stay hidden',async({page,request})=>{
  await mock(page,
    'Python,15,Задания,Практические задания,https://example.test/retired,',
    'Python,15,Доп. задания,Дополнительные задания,https://example.test/retired-extra,',
    'Python,15,Проекты,Пиксельный вирус: аркада в терминале,https://example.test/retired-game,',
    'Python,15,Проекты,Глитч-босс: битва за экран,https://example.test/retired-game-2,',
    'Python,15,Проекты,Новый внешний проект,https://example.test/keep,'
  )
  await page.goto(lesson('15','tasks'))
  await expect(page.locator('h1')).toContainText('Создание вирусов-имитаций')
  const projects=page.getByRole('region',{name:'Мини-проекты'})
  await expect(projects.locator('.practice-card>summary')).toHaveCount(3)
  await expect(page.getByRole('region',{name:'Практические задания'})).toHaveCount(0)
  await expect(page.getByRole('region',{name:'Дополнительные задания'})).toHaveCount(0)
  const card=projects.locator('.practice-card').filter({hasText:'Вирус-имитация: сбой текста'})
  await card.locator(':scope>summary').click()
  await card.getByText('Показать решение',{exact:true}).click()
  await expect(card.locator('.practice-answer code')).toContainText('import tkinter as tk')
  const [download]=await Promise.all([page.waitForEvent('download'),card.getByRole('link',{name:'Скачать проект'}).click()])
  expect(readFileSync(await download.path()).equals(readFileSync('public-content/lesson-packs/block-03/15/text-glitch.zip'))).toBe(true)
  await expect(page.locator('.sheet-list').getByText('Новый внешний проект')).toBeVisible()
  await expect(page.getByText('Глитч-босс: битва за экран')).toHaveCount(0)
  expect((await request.get('lesson-packs/block-03/15/tasks.md')).status()).toBe(404)
})

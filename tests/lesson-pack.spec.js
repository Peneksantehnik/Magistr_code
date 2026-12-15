import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import config from '../src/sheet-config.json' with {type:'json'}

const pack=JSON.parse(readFileSync('public-content/lesson-packs/block-01.json','utf8')).lessons
const ids=['1','1-2','2','3','4']
const lesson=(id,section='tasks')=>'./#/course/python/lesson/python-lesson-'+id+'?section='+section
const headers='Курс,Урок,Раздел,Название,Ссылка на материал,Ссылка на решение'
const mock=(page,...rows)=>page.route(config.csv,r=>r.fulfill({
  headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:[headers,...rows].join('\n')
}))
const tabs=page=>page.getByRole('navigation',{name:'Материалы урока'})

test('All first-block lessons keep the exercises and compact download controls',async({page})=>{
  await mock(page)
  for(const id of ids){
    await page.goto(lesson(id))
    const {tasks,extra,check}=pack['python-lesson-'+id]
    const group=page.getByRole('region',{name:'Практические задания'})
    await expect(group.locator('summary')).toHaveCount(tasks.exercises.length+(check?1:0))
    await expect(group.getByRole('link',{name:'Скачать все задания'})).toHaveAttribute('href',tasks.taskPath)
    if(tasks.solutionPath)await expect(group.getByRole('link',{name:'Скачать решения'})).toHaveAttribute('href',tasks.solutionPath)
    await tabs(page).getByRole('link',{name:'Доп. задания',exact:true}).click()
    await expect(page.getByRole('region',{name:'Дополнительные задания'}).locator('summary')).toHaveCount(extra.exercises.length)
  }
})

test('One expanded task at a time, phone layout, copy and download',async({page,context})=>{
  await mock(page)
  await context.grantPermissions(['clipboard-read','clipboard-write'])
  await page.setViewportSize({width:360,height:800})
  await page.goto(lesson('3'))
  const group=page.getByRole('region',{name:'Практические задания'})
  const rows=group.locator('details')
  await rows.nth(4).locator('summary').click()
  const opened=rows.nth(4)
  await expect(opened.locator('.markdown')).toContainText('3 1')
  await expect(opened.locator('.markdown')).toBeVisible()
  await expect(rows.first().locator('.markdown')).toBeHidden()
  await opened.getByRole('button',{name:'Скопировать условие'}).click()
  await expect(opened.getByRole('status')).toHaveText('Условие скопировано')
  await expect.poll(()=>page.evaluate(()=>navigator.clipboard.readText())).toContain('Места пронумерованы')
  await rows.first().locator('summary').click()
  await expect(opened.locator('.markdown')).toBeHidden()
  await expect(rows.first().locator('.markdown')).toBeVisible()
  const d=await Promise.all([page.waitForEvent('download'),group.getByRole('link',{name:'Скачать решения'}).click()])
  const filename=pack['python-lesson-3'].tasks.solutionPath
  expect(readFileSync(await d[0].path()).equals(readFileSync('public-content/'+filename))).toBe(true)
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(360)
})

test('Projects and typing self-check; no extra Drive copies in the lesson',async({page})=>{
  await mock(page,
    'Python,3,Задания,Практические задания,https://example.test/duplicate,',
    'Python,3,Задания,Ещё материал,https://example.test/separate,',
    'Python,3,Проекты,Планировщик видеопамяти,https://example.test/duplicate-project,',
    'Python,1.2,Ресурсы,Самопроверка,https://example.test/duplicate-check,'
  )
  await page.goto(lesson('3'))
  await expect(page.locator('.sheet-list').getByText('Ещё материал')).toBeVisible()
  await expect(page.locator('.sheet-list').getByText('Практические задания')).toHaveCount(0)
  await tabs(page).getByRole('link',{name:'Проекты',exact:true}).click()
  const project=page.getByRole('region',{name:'Мини-проекты'})
  await project.locator('summary',{hasText:'Планировщик видеопамяти'}).click()
  await expect(project.locator('.markdown')).toContainText('1200')
  await expect(project.getByRole('link',{name:'Скачать проект'})).toHaveAttribute('href',pack['python-lesson-3'].projects[0].projectPath)
  await expect(page.locator('.sheet-list').getByText('Планировщик видеопамяти')).toHaveCount(0)
  await page.goto(lesson('1-2'))
  const check=page.locator('details').filter({has:page.locator('summary',{hasText:'Самопроверка'})})
  await check.locator('summary').click()
  await expect(check.getByRole('link',{name:'Скачать самопроверку'})).toHaveAttribute('href',pack['python-lesson-1-2'].check.path)
  await expect(page.getByRole('link',{name:'Скачать решения'})).toHaveCount(0)
  await expect(tabs(page).getByRole('link',{name:'Ресурсы',exact:true})).toHaveCount(0)
})

test('Typing examples retain literal comment markers inside code fences',async({page})=>{
  await mock(page)
  await page.goto(lesson('1-2','extra'))
  const card=page.locator('details').filter({has:page.locator('summary',{hasText:'Переключение раскладок'})})
  await card.locator('summary').click()
  await expect(card.locator('pre code')).toHaveText('# Начало сцены\nprint("Start")\n# Конец сцены\nprint("End")\n')
})

test('Missing lesson packs do not hide existing resources',async({page})=>{
  await mock(page,'Python,3,Задания,Резервная ссылка,https://example.test/fallback,')
  await page.route('**/lesson-packs/block-01.json',r=>r.abort())
  await page.goto(lesson('3'))
  await expect(page.locator('.sheet-list').getByText('Резервная ссылка')).toBeVisible()
  await expect(page.locator('.practice-pack')).toHaveCount(0)
})

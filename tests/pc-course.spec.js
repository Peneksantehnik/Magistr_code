import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
const root='public-content/'
const data=name=>JSON.parse(readFileSync(root+'data/'+name+'.json','utf8'))
const items=data('materials').filter(m=>m.courseId==='pc')
const packs=JSON.parse(readFileSync(root+'lesson-packs/pc-worksheets.json','utf8')).lessons
const sheets=JSON.parse(readFileSync('src/sheet-config.json')).csv
test.beforeEach(async({page})=>{
  await page.route(sheets,r=>r.abort())
})
for(const width of [1366,390,320])test('PC course teacher flow at '+width,async({page})=>{
  await page.setViewportSize({width,height:850})
  await page.goto('./')
  await page.getByRole('link',{name:'Открыть курс Уверенный пользователь ПК',exact:true}).click()
  await expect(page.getByRole('heading',{name:'Уверенный пользователь ПК',exact:true})).toBeVisible()
  await expect(page.locator('.topics .entry')).toHaveCount(Object.keys(packs).length+1)
  await page.locator('.topics .entry').first().click()
  await expect(page.getByRole('heading',{name:'Компьютер',exact:true})).toBeVisible()
  await expect(page.getByText('Не удалось загрузить Google Таблицу')).toHaveCount(0)
  await page.locator('[data-lesson-disclosure=group-tasks]>summary').click()
  const region=page.getByRole('region',{name:'Практические задания'})
  await expect(region.locator('details.practice-card')).toHaveCount(packs['pc-lesson-01'].tasks.exercises.length)
  await region.locator('details.practice-card>summary').first().click()
  await expect(region.getByText(/индикатор громкости стоял на нуле/)).toBeVisible()
  await region.locator('details.practice-card[open]').getByText('Показать решение',{exact:true}).click()
  await expect(region.getByText(/Колонки уже воспроизводят звук/)).toBeVisible()
  for (const [label,path] of [['Скачать все задания',packs['pc-lesson-01'].tasks.taskPath],['Скачать решения',packs['pc-lesson-01'].tasks.solutionPath]]) {
    const [download]=await Promise.all([page.waitForEvent('download'),region.getByRole('link',{name:label}).click()])
    expect(readFileSync(await download.path()).equals(readFileSync(root+path))).toBe(true)
  }
  await page.locator('[data-lesson-disclosure=group-extra]>summary').click()
  const extra=page.getByRole('region',{name:'Дополнительные задания'})
  await expect(extra.locator('details.practice-card')).toHaveCount(packs['pc-lesson-01'].extra.exercises.length)
  await extra.locator('details.practice-card>summary').first().click()
  await extra.locator('details.practice-card[open]').getByText('Показать решение',{exact:true}).click()
  await expect(extra.getByText(/Камера передаёт видео/)).toBeVisible()
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
  await page.goto('./#/course/pc/lesson/pc-lesson-02?section=resources')
  await expect(page.getByText(/виртуальной Windows/)).toBeVisible()
  await page.locator('.resource-row').getByRole('link',{name:'Открыть карточку'}).first().click()
  await expect(page.getByRole('heading',{name:'Как проверить результат'})).toBeVisible()
  await expect(page.locator('.resource-detail a[target=_blank]')).toHaveAttribute('href',/blueedge/)
  await expect(page.locator('#demo, #solution')).toHaveCount(0)
})
test('All PC worksheet files and all external card routes render',async({page,request})=>{
  test.setTimeout(150000)
  await page.goto('./#/catalog?course=pc')
  await expect(page.locator('.item')).toHaveCount(items.length)
  await page.getByRole('checkbox',{name:'Задания с решениями'}).check()
  await expect(page.locator('.item')).toHaveCount(Object.keys(packs).length)
  for(const path of new Set(Object.values(packs).flatMap(({tasks,extra,projects=[]})=>[tasks.taskPath,tasks.solutionPath,extra.taskPath,extra.solutionPath,tasks.assetsPath,extra.assetsPath,...projects.flatMap(p=>[p.taskPath,p.projectPath])].filter(Boolean)))){
    const url=new URL(path,page.url())
    const r=await request.get(url.href)
    expect(r.ok(),path).toBe(true)
    expect((await r.body()).equals(readFileSync(root+path)),path).toBe(true)
  }
  for(const m of items.filter(x=>!x.worksheet)){
    await page.goto('./#/material/pc/'+m.slug)
    await expect(page.getByRole('heading',{level:1})).toHaveText(m.title)
    await expect(page.locator('.resource-detail a[target=_blank]')).toHaveAttribute('href',m.demo.url)
    await expect(page.getByRole('heading',{name:'Как проверить результат'})).toBeVisible()
  }
  await page.goto('./#/catalog?course=pc')
  const box=page.getByRole('searchbox')
  await box.fill('почему запись получилась немой'); await box.press('Enter')
  await expect(page.locator('.item')).toHaveCount(1)
  await page.getByRole('link',{name:'Открыть практику'}).click()
  await expect(page.getByRole('region',{name:'Практические задания'})).toBeVisible()
  await page.goto('./#/catalog?course=pc')
  await page.getByRole('searchbox').fill('Два пути до одного результата')
  await page.getByRole('searchbox').press('Enter')
  await expect(page.locator('.item')).toHaveCount(1)
})

test('Scratch intro has its own worksheet, resources and project; PC code downloads are separate',async({page})=>{
  await page.goto('./#/course/pc/lesson/pc-lesson-02-2')
  await expect(page.getByRole('heading',{name:'Знакомство со Scratch',exact:true})).toBeVisible()
  await page.getByRole('link',{name:'Доп. материалы',exact:true}).click()
  await expect(page.getByText('Оживи персонажа в первом уроке Scratch',{exact:true})).toBeVisible()
  await page.getByRole('link',{name:'Практика',exact:true}).click()
  await page.locator('[data-lesson-disclosure=group-projects]>summary').click()
  const project=page.getByRole('region',{name:'Мини-проекты'})
  await project.getByText('Ночной сигнал маяка',{exact:true}).click()
  const [download]=await Promise.all([page.waitForEvent('download'),project.getByRole('link',{name:'Скачать проект с примером'}).click()])
  const path=packs['pc-lesson-02-2'].projects[0].projectPath
  expect(readFileSync(await download.path()).equals(readFileSync(root+path))).toBe(true)
  await page.goto('./#/course/pc/lesson/pc-lesson-54?section=tasks')
  const tasks=page.getByRole('region',{name:'Практические задания'})
  await tasks.getByText(/Посчитай чётные/).click()
  await tasks.locator('details.practice-card[open]').getByText('Показать решение',{exact:true}).click()
  await expect(tasks.locator('pre code').filter({hasText:'value % 2 == 0'})).toBeVisible()
})

test('Every actual PC lesson has tasks, stretch work and projects; starter download works',async({page})=>{
  for(const [id,pack] of Object.entries(packs)){
    expect(pack.tasks.exercises.length,id).toBeGreaterThanOrEqual(2)
    expect(pack.extra.exercises.length,id).toBeGreaterThanOrEqual(1)
    expect(pack.projects.length,id).toBeGreaterThanOrEqual(1)
  }
  await page.goto('./#/course/pc/lesson/pc-lesson-03?section=tasks')
  const region=page.getByRole('region',{name:'Практические задания'})
  const [starter]=await Promise.all([page.waitForEvent('download'),region.getByRole('link',{name:'Скачать учебные файлы'}).click()])
  const path=packs['pc-lesson-03'].tasks.assetsPath
  expect(readFileSync(await starter.path()).equals(readFileSync(root+path))).toBe(true)
  await page.goto('./#/course/pc/lesson/pc-lesson-24?section=projects')
  const project=page.getByRole('region',{name:'Мини-проекты'})
  await project.getByText('Пульт шлюза: собери таблицу испытаний',{exact:true}).click()
  const [download]=await Promise.all([page.waitForEvent('download'),project.getByRole('link',{name:'Скачать проект с примером'}).click()])
  expect(readFileSync(await download.path()).equals(readFileSync(root+packs['pc-lesson-24'].projects[0].projectPath))).toBe(true)
})

test('PC opens a real picture from the checked project file',async({page})=>{
  await page.goto('./#/course/pc/lesson/pc-lesson-52?section=projects')
  const g=page.getByRole('region',{name:'Мини-проекты'})
  await g.getByText('Предмет и его карточка для портфолио',{exact:true}).click()
  const img=g.getByRole('img',{name:/Пример результата/})
  await expect(img).toBeVisible()
  await expect.poll(()=>img.evaluate(x=>x.naturalWidth)).toBe(720)
})

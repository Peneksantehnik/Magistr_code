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
  await expect(region.locator('details.practice-card')).toHaveCount(1)
  await region.locator('details.practice-card>summary').click()
  await expect(region.getByText(/Схема из четырёх устройств/)).toBeVisible()
  await region.getByText('Показать решение',{exact:true}).click()
  await expect(region.getByText(/Микрофон вводит звук/)).toBeVisible()
  for (const [label,path] of [['Скачать все задания',packs['pc-lesson-01'].tasks.taskPath],['Скачать решения',packs['pc-lesson-01'].tasks.solutionPath]]) {
    const [download]=await Promise.all([page.waitForEvent('download'),region.getByRole('link',{name:label}).click()])
    expect(readFileSync(await download.path()).equals(readFileSync(root+path))).toBe(true)
  }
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
  for(const path of Object.values(packs).flatMap(({tasks})=>[tasks.taskPath,tasks.solutionPath])){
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
  await box.fill('консультант для школьной студии'); await box.press('Enter')
  await expect(page.locator('.item')).toHaveCount(1)
  await page.getByRole('link',{name:'Открыть практику'}).click()
  await expect(page.getByRole('region',{name:'Практические задания'})).toBeVisible()
})

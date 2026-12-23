import {test,expect} from '@playwright/test'
import config from '../src/sheet-config.json' with {type:'json'}
import guides from '../src/resource-guides.json' with {type:'json'}
import {fixtureCSV,managedItems} from './sheet-fixture.js'

for(const width of [1440,390])test('Russian supplemental guide at '+width,async({page})=>{
  await page.setViewportSize({width,height:820})
  await page.route(config.csv,r=>r.fulfill({body:fixtureCSV(),contentType:'text/csv; charset=utf-8',headers:{'access-control-allow-origin':'*'}}))
  const relight=managedItems.find(m=>m.id==='python-0001')
  await page.goto('./#/course/python/lesson/'+relight.lessonIds[0]+'?section=resources')
  const row=page.locator('.resource-row').filter({hasText:guides[relight.id].title})
  await expect(row).toContainText(guides[relight.id].result)
  await row.getByRole('link',{name:'Открыть карточку'}).click()
  await expect(page.getByRole('heading',{level:1})).toHaveText(guides[relight.id].title)
  await expect(page.getByRole('heading',{name:'Как проверить результат'})).toBeVisible()
  await expect(page.getByRole('link',{name:'Открыть упражнение'})).toHaveAttribute('href',relight.demo.url)
  await expect(page.getByText('Loop Line → The Stairway',{exact:false})).toBeVisible()
  const hint=page.locator('.resource-hint')
  await expect(hint.locator('p')).toBeHidden()
  await hint.locator('summary').click()
  await expect(hint.locator('p')).toBeVisible()
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
  await page.screenshot({path:'/tmp/mag-resource-card-'+width+'.png'})
  const local=managedItems.find(m=>m.id==='python-0134')
  await page.goto('./#/material/python/'+local.slug)
  await expect(page.getByRole('heading',{name:guides[local.id].title})).toBeVisible()
  await expect(page.locator('figure img')).toBeVisible()
  await page.locator('#solution summary').click()
  await expect(page.locator('#solution pre code').first()).not.toContainText('Загрузка…')
})

test('Python Farmer guide matches both CSV lesson placements and the verified guest route',async({page})=>{
  const farm=managedItems.find(m=>m.id==='python-0163')
  expect(farm.lessonIds).toEqual(['python-lesson-12','python-lesson-6'])
  await page.route(config.csv,r=>r.fulfill({body:fixtureCSV(),contentType:'text/csv; charset=utf-8',headers:{'access-control-allow-origin':'*'}}))
  for (const lesson of farm.lessonIds) {
    await page.goto('./#/course/python/lesson/'+lesson+'?section=resources')
    const row=page.locator('.resource-row').filter({hasText:guides[farm.id].title})
    await row.getByRole('link',{name:'Открыть карточку'}).click()
    await expect(page.getByRole('heading',{level:1})).toHaveText(guides[farm.id].title)
    await expect(page.getByText('при пяти посадках 5/6, при шести 6/6',{exact:false})).toBeVisible()
    await expect(page.getByText('на 6-й и на 5-й день без изменения кода',{exact:false})).toBeVisible()
    await expect(page.getByRole('link',{name:'Открыть упражнение'})).toHaveAttribute('href',guides[farm.id].correctedSource)
    await page.locator('.resource-hint summary').click()
    await expect(page.getByText('Выключи Auto',{exact:false})).toBeVisible()
  }
})

test('micro:bit step counter guide stays on both published lessons and explains simulator reset',async({page})=>{
  const card=managedItems.find(m=>m.id==='python-0011')
  expect(card.lessonIds).toEqual(['python-lesson-13','python-lesson-16'])
  await page.route(config.csv,r=>r.fulfill({body:fixtureCSV(),contentType:'text/csv; charset=utf-8',headers:{'access-control-allow-origin':'*'}}))
  for(const lesson of card.lessonIds){
    await page.goto('./#/course/python/lesson/'+lesson+'?section=resources')
    const row=page.locator('.resource-row').filter({hasText:guides[card.id].title})
    await row.getByRole('link',{name:'Открыть карточку'}).click()
    await expect(page.getByRole('heading',{level:1})).toHaveText(guides[card.id].title)
    await expect(page.getByRole('link',{name:'Открыть руководство'})).toHaveAttribute('href',guides[card.id].originalSource)
    await expect(page.getByText('В списке Select gesture оставь shake',{exact:false})).toBeVisible()
    await expect(page.getByText('после второго 2. Нажми Reset',{exact:false}).first()).toBeVisible()
  }
})

test('Pyxel Jump guide distinguishes automatic bounce, restart and original source',async({page})=>{
  const card=managedItems.find(m=>m.id==='python-0189')
  expect(card.lessonIds).toEqual(['python-lesson-39'])
  await page.route(config.csv,r=>r.fulfill({body:fixtureCSV(),contentType:'text/csv; charset=utf-8',headers:{'access-control-allow-origin':'*'}}))
  await page.goto('./#/course/python/lesson/'+card.lessonIds[0]+'?section=resources')
  const row=page.locator('.resource-row').filter({hasText:guides[card.id].title})
  await row.getByRole('link',{name:'Открыть карточку'}).click()
  await expect(page.getByRole('heading',{level:1})).toHaveText(guides[card.id].title)
  await expect(page.getByRole('link',{name:'Запустить игру'})).toHaveAttribute('href',card.demo.url)
  await expect(page.getByRole('link',{name:/Оригинальный ресурс/})).toHaveAttribute('href',guides[card.id].originalSource)
  await expect(page.getByText('он отскакивает сам',{exact:false})).toBeVisible()
  await expect(page.getByText('старые очки сбросятся',{exact:false}).first()).toBeVisible()
})

test('Turtle guide separates the guest run and local download from cloud saving',async({page})=>{
  const card=managedItems.find(m=>m.id==='python-0013')
  expect(new Set(card.lessonIds)).toEqual(new Set(['python-lesson-5','python-lesson-14']))
  await page.route(config.csv,r=>r.fulfill({body:fixtureCSV(),contentType:'text/csv; charset=utf-8',headers:{'access-control-allow-origin':'*'}}))
  await page.goto('./#/material/python/'+card.slug)
  await expect(page.getByRole('heading',{level:1})).toHaveText(guides[card.id].title)
  await expect(page.getByRole('link',{name:'Открыть руководство'})).toHaveAttribute('href',guides[card.id].originalSource)
  await expect(page.getByText('Turtle Snow Flakes starter project',{exact:false})).toBeVisible()
  await expect(page.getByText('в ZIP будет main.py',{exact:false}).first()).toBeVisible()
  await page.locator('.resource-hint summary').click()
  await expect(page.getByText('полотно пустое',{exact:false})).toBeVisible()
})

test('Typography game Russian guide distinguishes the two actual controls',async({page})=>{
 await page.goto('./#/material/design/design-typography-triangle')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://betterwebtype.com/triangle/')
 await expect(page.getByText(/перетащи ползунок Line-height.*Next Level.*ползунком Line width/)).toBeVisible()
 await expect(page.locator('.resource-outcome').getByText(/Четыре снимка: два интерлиньяжа/)).toBeVisible()
 await page.getByText('Язык и условия доступа',{exact:true}).click()
 await expect(page.getByText(/Первые два раунда отработали в гостевом браузере/)).toBeVisible()
})

test('Easing Golf tells learners what to observe and finish in guest practice',async({page})=>{
 await page.goto('./#/material/web-development/easing-golf')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://fun.alevasquez.dev/easing-golf')
 await expect(page.getByText(/Нажми Putt.*Handle 1.*Finish practice/)).toBeVisible()
 await page.getByText('Язык и условия доступа',{exact:true}).click()
 await expect(page.getByText(/Гостем без входа пройдены тренировка и первый зачётный уровень/)).toBeVisible()
})

test('Compute It explains the verified guest keyboard and trace route',async({page})=>{
 await page.goto('./#/material/game-development/game-compute-trace')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://compute-it.toxicode.fr/')
 await expect(page.getByText(/выбери 0.*уровне 3: разверни repeat/)).toBeVisible()
 await page.getByText('Язык и условия доступа',{exact:true}).click()
 await expect(page.getByText(/Гостем без входа пройдены уровни 0–3/)).toBeVisible()
})

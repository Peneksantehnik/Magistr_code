import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import cfg from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const file='public-content/courses/web-development/materials/web-development-6206/fifth-card.html'

test('Grid card links the real MDN task and downloads exact offline HTML',async({page})=>{
 await page.route(cfg.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv',body:fallback.csv}))
 await page.goto('./#/material/web-development/mdn-grid-tracks')
 await expect(page.getByRole('heading',{level:1})).toHaveText('MDN: три равные колонки и пятая карточка')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Test_your_skills/Grid')
 await expect(page.getByText(/В HTML уже четыре карточки/)).toBeVisible()
 const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать тренажёр «Пятая карточка» (.html)',exact:true}).click()])
 expect(d.suggestedFilename()).toBe('fifth-card.html')
 expect(readFileSync(await d.path()).equals(readFileSync(file))).toBe(true)
})
test('Offline HTML checks a real grid at 320px, mismatches and reset',async({page,context})=>{
 const outside=[]
 await context.route(/^https?:/i,r=>{outside.push(r.request().url());return r.abort()})
 await page.setViewportSize({width:320,height:785})
 await page.goto(pathToFileURL(resolve(file)).href)
 const add=page.getByRole('button',{name:'Добавить пятую карточку'}), select=(label,value)=>page.getByLabel(label,{exact:true}).selectOption(value)
 const cards=page.locator('#cards > li'), status=page.getByRole('status')
 await expect(cards).toHaveCount(4)
 await add.click();await expect(status).toContainText('Сначала выбери ряд и колонку')
 await select('Колонки','3');await select('Промежуток','20')
 await select('Прогноз: ряд','2');await select('Прогноз: колонка','2')
 await add.click()
 await expect(cards).toHaveCount(5);await expect(add).toBeDisabled()
 await expect(status).toContainText('ряд 2, колонка 2. Прогноз совпал.')
 const layout=await page.locator('#cards').evaluate(el=>{
   const nodes=[...el.children].map(n=>n.getBoundingClientRect())
   return {cols:getComputedStyle(el).gridTemplateColumns.split(' '),gap:getComputedStyle(el).gap,row2:nodes[4].top===nodes[3].top,col2:nodes[4].left===nodes[1].left,overflow:document.documentElement.scrollWidth>innerWidth}
 })
 expect(layout.cols).toHaveLength(3)
 expect(Math.max(...layout.cols.map(parseFloat))-Math.min(...layout.cols.map(parseFloat))).toBeLessThan(.1)
 expect(layout).toMatchObject({gap:'20px',row2:true,col2:true,overflow:false})
 await page.getByRole('button',{name:'Начать заново'}).click()
 await expect(cards).toHaveCount(4);await expect(add).toBeEnabled()
 await expect(page.getByLabel('Колонки',{exact:true})).toHaveValue('2')
 await select('Колонки','4');await select('Прогноз: ряд','3');await select('Прогноз: колонка','3');await add.click()
 await expect(status).toContainText('ряд 2, колонка 1. Прогноз не совпал.')
 expect(outside).toHaveLength(0)
})
test('Squareish distinguishes the free observed jump from the student drawing',async({page})=>{
 await page.route(cfg.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv',body:fallback.csv}))
 await page.goto('./#/material/unity-development/unity-squareish-shape-switch')
 await expect(page.getByRole('heading',{level:1})).toContainText('SQUAREISH')
 await expect(page.getByText(/Нажми и отпусти ↓/)).toBeVisible()
})

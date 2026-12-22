import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const rows=JSON.parse(readFileSync('public-content/data/materials.json','utf8')).filter(m=>['game-development-7202','game-development-7705','game-development-7706','game-development-7707'].includes(m.id))
test('Play Lab points directly to the tested contact event; no claim of disappearing item',async({page})=>{
 await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
 const m=rows.find(m=>m.id==='game-development-7202')
 await page.goto('./#/material/game-development/'+m.slug)
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://studio.code.org/courses/playlab/units/1/lessons/1/levels/8')
 await expect(page.getByText('Score: 1 и завершение Puzzle 8.',{exact:false}).first()).toBeVisible()
 await expect(page.getByText('На этом уровне предмет не исчезает по добавленным блокам.',{exact:false})).toBeHidden()
 await page.getByText('Подсказка или усложнение',{exact:true}).click()
 await expect(page.getByText('На этом уровне предмет не исчезает по добавленным блокам.',{exact:false})).toBeVisible()
})
test('Changed guest materials remain attached to all original lessons',async({page})=>{
 await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
 for(const m of rows)for(const id of m.lessonIds){
  await page.goto('./#/course/game-development/lesson/'+id)
  await page.getByRole('navigation',{name:'Материалы урока'}).getByRole('link',{name:/Доп.*материалы/i}).click()
  await expect(page.locator('a[href*="'+m.slug+'"]').first()).toBeVisible()
 }
})

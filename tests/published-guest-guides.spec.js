import {test,expect} from '@playwright/test'
import cfg from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
import {readFileSync} from 'node:fs'

const ids=['pc-user-0104','pc-user-0108','pc-user-0109','pc-user-0112','unity-development-7113','unity-development-7115','design-7101','design-7107','design-7109','game-development-7102','game-development-7105']
const rows=JSON.parse(readFileSync('public-content/data/materials.json'))
for(const id of ids){
 const r=rows.find(m=>m.id===id)
 test('verified guest route appears in the student card: '+id,async({page})=>{
  await page.route(cfg.csv,x=>x.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:390,height:844})
  await page.goto('./#/material/'+r.courseId+'/'+r.slug)
  await expect(page.getByRole('heading',{level:1})).toHaveText(r.title)
  await expect(page.getByRole('link',{name:r.type==='simulation'?'Открыть симулятор':'Открыть упражнение',exact:true})).toHaveAttribute('href',r.demo.url)
  await expect(page.getByText(r.guide.task,{exact:true})).toBeVisible()
  await expect(page.getByText(r.guide.result,{exact:true})).toBeVisible()
  await page.getByText('Язык и условия доступа',{exact:true}).click()
  await expect(page.getByText(r.restrictions[0],{exact:true})).toBeVisible()
  expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
 })
}

import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import config from '../src/sheet-config.json' with {type:'json'}
import {fixtureCSV} from './sheet-fixture.js'
const catalog=JSON.parse(readFileSync('public-content/data/materials.json'))
const allowed=JSON.parse(readFileSync('src/runner/approved.json'))
const demos=catalog.filter(m=>m.demo.type==='pyodide'&&(process.env.CANDIDATES||allowed[m.id]))
test.describe.configure({mode:'parallel'})
for(const m of demos)test(m.id+' · '+m.title,async({page})=>{
  const path='./#/material/'+m.courseId+'/'+m.slug
  const errors=[]
  page.on('pageerror',err=>errors.push(String(err)))
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fixtureCSV()}))
  await page.goto(path)
  const start=page.locator('#start'), stop=page.locator('#stop'), status=page.locator('#status')
  const block='**/'+m.demo.path
  await page.route(block,route=>route.fulfill({status:503,body:''}))
  await start.click()
  await expect(status).toContainText('Ошибка запуска')
  await page.unroute(block)
  await start.click()
  await expect(status).toContainText('Загрузка')
  await stop.click()
  await expect(status).toHaveText('Остановлено')
  for(let n=0;n<2;n++){
    await start.click()
    await expect(status).toHaveText(/Выполнено|Ошибка|загрузить|Превышено/,{timeout:65000})
    expect(await status.innerText()).toBe('Выполнено')
    const output=page.locator('#output')
    await expect(output).toBeVisible()
    const result=(await output.textContent()).trim()
    if(m.id==='python-0128'){
      expect(result).toContain('Результат: 11')
      expect(result).toContain('Результат: 20')
      expect(result).toContain('BINARY_OP')
    }else if(m.id==='python-0136'){
      expect(result.match(/Ошибка меньше 1e-6/g)).toHaveLength(2)
      expect(result).toContain('-1.781')
    }else expect(result).toBe(m.preview.text.trim())
  }
  expect(errors).toEqual([])
})

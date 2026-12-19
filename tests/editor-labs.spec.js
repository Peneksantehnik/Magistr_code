import {test,expect} from '@playwright/test'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
test('two replaced Web resources have anonymous native actions instead of gated editor links',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:390,height:844})
  await page.goto('./#/material/web-development/tilda-breakpoints')
  await page.getByRole('button',{name:'960 px · модель',exact:true}).click()
  await expect(page.locator('[data-lab-feedback]')).toContainText('два столбца')
  await page.getByRole('button',{name:'360 px · модель',exact:true}).click()
  await expect(page.locator('[data-lab-feedback]')).toContainText('один столбец')
  expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
  await page.goto('./#/material/web-development/fewshot-html-output')
  await page.getByRole('button',{name:'Проверить HTML',exact:true}).click()
  await expect(page.locator('[data-lab-feedback]')).toContainText('Заголовков h1: 0. Целей для #programme: 0.')
  await page.getByRole('button',{name:'Вариант Б',exact:true}).click()
  await page.getByRole('button',{name:'Проверить HTML',exact:true}).click()
  await expect(page.locator('[data-lab-feedback]')).toContainText('Обе проверки пройдены.')
  await expect(page.locator('.resource-primary a')).toHaveCount(0)
})

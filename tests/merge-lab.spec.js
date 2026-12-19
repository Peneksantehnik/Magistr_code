import {test,expect} from '@playwright/test'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

test('one-turn merge lab checks direction, empty cells, score and duplicate merging without login',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:390,height:844})
  await page.goto('./#/material/game-development/game-more-classic-2048-one-merge')
  const lab=page.locator('[data-merge-lab]'), output=lab.getByRole('status')
  await lab.getByRole('button',{name:'Сдвинуть влево'}).click()
  await expect(output).toHaveText('После хода: 4 · 4 · пусто · пусто. Очки: 4. Слияний: 1.')
  await lab.getByRole('button',{name:'Сдвинуть вправо'}).click()
  await expect(output).toHaveText('После хода: пусто · пусто · 4 · 4. Очки: 4. Слияний: 1.')
  await lab.getByRole('button',{name:'4, 4, 4, 4',exact:true}).click()
  await lab.getByRole('button',{name:'Сдвинуть влево'}).click()
  await expect(output).toHaveText('После хода: 8 · 8 · пусто · пусто. Очки: 16. Слияний: 2.')
  await lab.getByRole('button',{name:'2, пусто, 2, 4',exact:true}).click()
  await lab.getByRole('button',{name:'Сдвинуть влево'}).click()
  await expect(output).toHaveText('После хода: 4 · 4 · пусто · пусто. Очки: 4. Слияний: 1.')
  await expect(page.locator('.resource-primary a')).toHaveCount(0)
  expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
})

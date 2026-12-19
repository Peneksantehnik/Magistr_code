import {test,expect} from '@playwright/test'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
test('two Unity learning models work without Asset Store or Unity Editor',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:390,height:844})
  await page.goto('./#/material/unity-development/unity-unity-bunny-switch-depth')
  const visit=async name=>page.getByRole('button',{name,exact:true}).click()
  const status=page.locator('[data-level-result]')
  await visit('Дерево за дорогой')
  await expect(page.locator('[data-path-scene]')).toHaveAttribute('data-depth','clear')
  await expect(status).toContainText('Путь читается целиком')
  await visit('Дерево перед дорогой')
  await expect(page.locator('[data-path-scene]')).toHaveAttribute('data-depth','hidden')
  await expect(page.locator('.resource-primary a')).toHaveCount(0)
  await page.goto('./#/material/unity-development/unity-unity-kart-lane')
  for(const [btn,sign,result] of [
    ['Ранняя подсказка',3,'Поворот пройден'],
    ['Поздняя подсказка',5,'слишком поздно']
  ]){
    await visit(btn)
    await expect(page.getByRole('button',{name:'Начать поворот'})).toBeDisabled()
    for(let i=0;i<sign;i++)await visit('Следующий участок')
    await visit('Начать поворот')
    for(let i=sign;i<6;i++)await visit('Следующий участок')
    await expect(status).toContainText(result)
  }
  expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
})

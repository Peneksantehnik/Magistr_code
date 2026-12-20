import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'

test('Unity checkpoint game trains both retry distances without registration',async({page})=>{
  await page.goto('./#/material/unity-development/unity-unity-explorer-checkpoint')
  const launch=page.getByRole('link',{name:'Открыть практикум',exact:true})
  const [file]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать практикум (.html)',exact:true}).click()])
  const href=await launch.getAttribute('href')
  expect(file.suggestedFilename()).toBe('checkpoint-lab.html')
  expect(readFileSync(await file.path())).toEqual(readFileSync('public-content/'+href))
  const [play]=await Promise.all([page.waitForEvent('popup'),launch.click()])
  await play.setViewportSize({width:360,height:720})
  const right=()=>play.getByRole('button',{name:'→ Вправо'}).click()
  const down=()=>play.getByRole('button',{name:'↓ Вниз'}).click()
  await expect(play.getByRole('heading',{name:'Ретранслятор: где поставить точку повтора'})).toBeVisible()
  await down()
  await expect(play.getByRole('status')).toContainText('Возврат: «Старт»')
  for(const [mode,checkpoint,repeat] of [['У склада','Склад','2'],['Перед мостиком','Изгиб','1']]){
    await play.getByRole('button',{name:mode,exact:true}).click()
    await right();await right();await right();await down()
    await expect(play.getByRole('status')).toContainText('Возврат: «'+checkpoint+'»')
    for(let n=0;n<Number(repeat);n++)await right()
    await expect(play.locator('#repeat')).toHaveText(repeat)
    await play.keyboard.press('ArrowUp')
    await expect(play.getByRole('status')).toContainText('Ретранслятор доставлен')
  }
  expect(await play.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(360)
})

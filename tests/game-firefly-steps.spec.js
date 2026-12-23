import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const path='public-content/courses/game-development/materials/game-development-7108/firefly-steps.html'
test('original and no-flash local alternative are both available',async({page})=>{
 await page.goto('./#/material/game-development/game-fireflies-signals')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://ncase.me/fireflies/')
 const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать «Сигнал по цепочке» (.html)',exact:true}).click()])
 expect(readFileSync(await d.path())).toEqual(readFileSync(path))
})
test('range changes and reset are observable without network',async({page,context})=>{
 await context.setOffline(true)
 await page.goto(pathToFileURL(resolve(path)).href)
 const next=page.getByRole('button',{name:'Следующий шаг',exact:true}), trace=page.locator('#log tr')
 for(const [range,exp] of [['0',['А','Никто','Б, В']],['2',['А','Б','В']],['4',['А','Б, В','А']]]){
  await page.locator('#range').selectOption(range);await expect(trace).toHaveCount(0)
  for(let i=0;i<3;i++)await next.press('Enter')
  expect(await trace.locator('td:nth-child(2)').allTextContents()).toEqual(exp)
  await expect(next).toBeDisabled()
 }
 await page.getByRole('button',{name:'Сначала',exact:true}).click()
 await expect(trace).toHaveCount(0);await expect(next).toBeEnabled()
})

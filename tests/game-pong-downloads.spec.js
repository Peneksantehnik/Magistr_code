import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
const dir='public-content/courses/game-development/materials/game-development-7203/'
for(const width of [375,1280])test('Scratch Pong direct files and optional source '+width,async({page})=>{
 await page.setViewportSize({width,height:840})
 await page.goto('./#/material/game-development/game-scratch-pong-bounce')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://scratch.mit.edu/projects/editor/')
 await expect(page.getByRole('link',{name:'Оригинальный ресурс · scratch.mit.edu'})).toHaveAttribute('href','https://scratch.mit.edu/help/studio/tips/howto/pgametip7/')
 for(const [kind,label] of [['starter','заготовку'],['example','пример']]){
  const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать '+label+' отскока (.sb3)'}).click()])
  expect(readFileSync(await d.path())).toEqual(readFileSync(dir+'paddle-bounce-'+kind+'.sb3'))
 }
})

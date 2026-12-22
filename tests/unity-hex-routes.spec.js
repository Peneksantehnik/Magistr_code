import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const file='public-content/courses/unity-development/materials/unity-development-7114/two-tile-routes.html'
test('Unity tile card keeps source and downloads original playable HTML',async({page})=>{
 await page.goto('./#/material/unity-development/unity-hex-step-preview')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://www.redblobgames.com/grids/hexagons/')
 const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать «Две карты, одна отметка» (.html)',exact:true}).click()])
 expect(readFileSync(await d.path())).toEqual(readFileSync(file))
})
for(const width of [320,1000])test('Offline square and axial hex paths at '+width,async({page,context})=>{
 await page.setViewportSize({width,height:800})
 const external=[]
 page.on('request',r=>{if(/^https?:/.test(r.url()))external.push(r.url())})
 await context.setOffline(true)
 await page.goto(pathToFileURL(resolve(file)).href)
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
 const sq=page.locator('[data-board=square]'),hex=page.locator('[data-board=hex]')
 await expect(sq.getByRole('button',{name:'Вправо-вверх',exact:true})).toHaveCount(0)
 const step=(board,name)=>board.getByRole('button',{name,exact:true}).click()
 for(const dir of ['Вправо','Вправо'])await step(sq,dir)
 await expect(sq.getByRole('button',{name:'Вправо',exact:true})).toBeDisabled()
 for(const dir of ['Вверх','Вверх'])await step(sq,dir)
 await expect(sq.getByRole('status')).toHaveText('Финиш! Ходов: 4. Кратчайший путь: 4.')
 for(const dir of ['Вправо-вверх','Вправо-вверх'])await step(hex,dir)
 await expect(hex.getByRole('status')).toHaveText('Финиш! Ходов: 2. Кратчайший путь: 2.')
 await expect(hex.getByRole('button',{name:'Влево',exact:true})).toBeDisabled()
 await step(hex,'Сначала')
 await expect(hex.getByRole('status')).toHaveText('Фишка (0, 0). Ходов: 0.')
 for(const dir of ['Вправо','Вверх','Вправо-вверх'])await step(hex,dir)
 await expect(hex.getByRole('status')).toHaveText('Финиш! Ходов: 3. Кратчайший путь: 2.')
 expect(external).toEqual([])
})

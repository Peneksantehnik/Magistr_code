import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const p='public-content/courses/web-development/materials/web-development-6807/'
const files=['workshop-checklist-starter.html','workshop-checklist-example.html']
test('range exercise keeps the source and both standalone downloads',async({page})=>{
 await page.goto('./#/material/web-development/js30-range')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://github.com/wesbos/JavaScript30/tree/master/10%20-%20Hold%20Shift%20and%20Check%20Checkboxes')
 for(const [i,word] of ['заготовку','пример'].entries()){
   const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:`Скачать ${word} «Список мастерской» (.html)`,exact:true}).click()])
   expect(readFileSync(await d.path())).toEqual(readFileSync(p+files[i]))
 }
})
for(const width of [320,1000]) for(const [i,file] of files.entries())test(file+' works offline at '+width,async({page,context})=>{
 await context.setOffline(true)
 await page.setViewportSize({width,height:800})
 const requests=[];page.on('request',req=>{if(/^https?:/.test(req.url())) requests.push(req.url())})
 await page.goto(pathToFileURL(resolve(p+file)).href)
 const expected=i?'Отмечено: 3 (2, 3, 4)':'Отмечено: 2 (2, 4)'
 const boxes=page.getByRole('checkbox'), status=page.getByRole('status')
 const reset=()=>page.getByRole('button',{name:'Снять все отметки',exact:true}).click()
 await boxes.nth(1).click();await boxes.nth(3).click({modifiers:['Shift']});await expect(status).toHaveText(expected)
 await reset();await page.locator('label').nth(3).click();await page.locator('label').nth(1).click({modifiers:['Shift']});await expect(status).toHaveText(expected)
 await reset();await boxes.nth(1).press('Space');await boxes.nth(3).press('Shift+Space');await expect(status).toHaveText(expected)
 if(i){await boxes.nth(1).press('Shift+Space');await expect(status).toHaveText('Отмечено: 0')}
 await reset();await boxes.nth(3).click();await expect(status).toHaveText('Отмечено: 1 (4)')
 expect(requests).toEqual([])
})

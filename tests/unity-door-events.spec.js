import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const file='public-content/courses/unity-development/materials/unity-development-7118/plate-and-door.html'
test('Unity door card keeps the historical source and opens the locally verified exercise',async({page})=>{
 await page.goto('./#/material/unity-development/unity-kit2d-door-state')
 await expect(page.getByRole('link',{name:'Открыть руководство',exact:true})).toHaveAttribute('href','https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/monobehaviour/ontriggerenter2d')
 await expect(page.getByRole('link',{name:/Оригинальный ресурс/})).toHaveAttribute('href','https://learn.unity.com/learn/tutorial/video-2d-game-kit-walkthrough')
 await expect(page.getByRole('link',{name:'Открыть «Плита и дверь»',exact:true})).toHaveAttribute('href',file.replace('public-content/',''))
 const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать «Плита и дверь» (.html)',exact:true}).click()])
 expect(readFileSync(await d.path())).toEqual(readFileSync(file))
})
for(const width of [320,1000])test('door separates contact from connection offline at '+width,async({page,context})=>{
 await context.setOffline(true)
 await page.setViewportSize({width,height:800})
 const req=[];page.on('request',r=>{if(/^https?:/.test(r.url()))req.push(r.url())})
 await page.goto(pathToFileURL(resolve(file)).href)
 const field=page.getByRole('group',{name:/Поле/}), status=page.getByRole('status')
 const step=key=>field.press('Arrow'+key)
 await step('Right'); await step('Right'); await expect(status).toHaveText('Проход закрыт. Дверь закрыта.')
 await step('Up'); await expect(status).toHaveText('Плита передала сигнал. Дверь открыта.')
 await step('Down'); await step('Up'); await expect(status).toHaveText('На плите повторно; нового открытия нет. Дверь открыта.')
 await step('Down'); await step('Right')
 await page.getByRole('button',{name:'Вправо',exact:true}).click()
 await expect(status).toHaveText('Фишка дошла до выхода. Дверь открыта.')
 await page.getByRole('button',{name:'Начать заново',exact:true}).click()
 await expect(status).toHaveText('Фишка на старте. Дверь закрыта.')
 await page.getByRole('checkbox',{name:'Плита связана с дверью',exact:true}).uncheck()
 await step('Right'); await step('Up'); await expect(status).toHaveText('На плите; сигнал не подключён. Дверь закрыта.')
 await step('Down'); await step('Right'); await expect(status).toHaveText('Проход закрыт. Дверь закрыта.')
 expect(req).toEqual([])
})

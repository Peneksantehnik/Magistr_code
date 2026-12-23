import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const path='public-content/courses/pc-user/materials/pc-user-0120/montage-desk.html'
test('video-editing quiz and native offline model remain separate',async({page})=>{
 await page.goto('./#/material/pc-user/video-editing-understand-timeline')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://mentoraforge.com/free-resources/kids-academy/games/video-editing-basics/index.html')
 await expect(page.getByText(/предпросмотр и самопроверка работают без интернета/i)).toBeVisible()
 const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать «Монтажный стол» (.html)',exact:true}).click()])
 expect(readFileSync(await d.path())).toEqual(readFileSync(path))
})
for(const width of [320,1000])test('montage checks the clips and tracks offline at '+width,async({page,context})=>{
 await context.setOffline(true)
 await page.setViewportSize({width,height:800})
 const requests=[];page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url())})
 await page.goto(pathToFileURL(resolve(path)).href)
 const b=name=>page.getByRole('button',{name,exact:true})
 await b('Проверить монтаж').click()
 await expect(page.getByRole('status')).toContainText('поставь процесс до результата')
 await b('Руки в работе: раньше').press('Enter')
 await page.locator('#trim').selectOption('4')
 await page.locator('#caption').check()
 await page.locator('#music').check()
 await b('С начала').click()
 await b('Следующая сцена').click()
 await expect(page.locator('#preview')).toContainText('2–6 с')
 await expect(page.locator('#preview .sub')).toBeVisible()
 await b('Следующая сцена').click()
 await expect(page.locator('#preview .sub')).toBeHidden()
 await b('Проверить монтаж').click()
 await expect(page.getByRole('status')).toContainText('Готово: 9 секунд')
 await b('Сбросить').click()
 await expect(page.locator('#duration')).toHaveText('Длительность ролика: 11 с')
 expect(requests).toEqual([])
})

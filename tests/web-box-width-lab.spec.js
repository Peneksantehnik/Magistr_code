import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const path='public-content/courses/web-development/materials/web-development-7004/box-width-lab.html'
test('box model card preserves original and downloads an independent HTML',async({page})=>{
 await page.goto('./#/material/web-development/lab-box-sizing')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://0xelitesystem.github.io/css-box-model-explorer/')
 const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать «Карточка в рамке» (.html)',exact:true}).click()])
 expect(readFileSync(await d.path())).toEqual(readFileSync(path))
})
for(const width of [320,1000])test('uses rendered geometry and distinguishes margin at '+width,async({page,context})=>{
 await context.setOffline(true);await page.setViewportSize({width,height:760})
 const req=[],errs=[];page.on('request',r=>{if(/^https?:/.test(r.url()))req.push(r.url())});page.on('pageerror',e=>errs.push(e.message))
 await page.goto(pathToFileURL(resolve(path)).href)
 const expectWidths=async (a,b,c)=>{for(const [id,w] of [['content',a],['border',b],['occupied',c]])await expect(page.locator('#'+id)).toContainText(w+' px')}
 await expectWidths(200,240,280)
 await page.locator('#mode').selectOption('border-box');await expectWidths(160,200,240)
 await page.locator('#pad').fill('30');await expectWidths(146,200,240)
 await page.locator('#margin').fill('50');await expectWidths(146,200,270)
 await page.locator('#mode').selectOption('content-box');await expectWidths(200,254,324)
 await page.getByRole('button',{name:'Сбросить',exact:true}).press('Enter');await expectWidths(200,240,280)
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBe(width)
 expect(req).toEqual([]);expect(errs).toEqual([])
})

import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const file='public-content/courses/web-development/materials/web-development-6106/club-tab-order.html';
test('Tab Order card retains original and downloads standalone HTML',async({page})=>{
 await page.goto('./#/material/web-development/tab-order')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://fun.alevasquez.dev/tab-order')
 const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать «Как Tab обходит страницу» (.html)',exact:true}).click()])
 expect(readFileSync(await d.path())).toEqual(readFileSync(file))
})
for(const width of [320,1000]) test('focus order differs from visual order in only the broken demo '+width,async({page,context})=>{
 await context.setOffline(true);
 await page.setViewportSize({width,height:800});
 const requests=[];
 page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url())});
 await page.goto(pathToFileURL(resolve(file)).href);
 for(const [letter,id,first,second] of [['А','broken','Кружки','Расписание'],['Б','fixed','Расписание','Кружки']]){
  const start=page.getByRole('button',{name:'Начать проверку '+letter});
  const article=page.locator('article').filter({has:start});
  const link=name=>article.getByRole('link',{name,exact:true});
  const sched=await link('Расписание').boundingBox(), clubs=await link('Кружки').boundingBox();
  expect(sched.y).toBeLessThan(clubs.y);
  await start.click();
  for(const name of [first,second,'Контакты']){
   await page.keyboard.press('Tab');await expect(link(name)).toBeFocused();
  }
  await expect(page.locator('#'+id)).toHaveText(first+' → '+second+' → Контакты');
  await page.keyboard.press('Shift+Tab');await expect(link(second)).toBeFocused();
  await start.click();await expect(page.locator('#'+id)).toHaveText('Нажми Tab. Порядок появится здесь.');
 }
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
 expect(requests).toEqual([]);
})

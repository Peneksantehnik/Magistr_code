import {test,expect} from '@playwright/test'
import cfg from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

async function open(page,id){
 await page.route(cfg.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
 await page.setViewportSize({width:390,height:844})
 await page.goto('./#/material/design/'+id)
 return page.locator('[data-design-lab]')
}

test('click vs trigger distinction is playable without PowerPoint',async({page})=>{
 const lab=await open(page,'design-ppt-trigger'),r=lab.getByRole('status')
 await lab.getByRole('button',{name:'Щёлкнуть по фону'}).click()
 await expect(r).toHaveText('Порядок открытия: А.')
 await lab.getByRole('button',{name:'Каждой кнопке свой ответ'}).click()
 await lab.getByRole('button',{name:'Щёлкнуть по фону'}).click()
 await expect(r).toHaveText('Фон не открывает ответ.')
 await lab.getByRole('button',{name:'Нажать Б'}).click()
 await lab.getByRole('button',{name:'Нажать А'}).click()
 await expect(r).toHaveText('Порядок открытия: Б, А.')
 await lab.getByRole('button',{name:'Нажать А'}).click()
 await expect(r).toHaveText('Порядок открытия: Б, А.')
 await expect(page.locator('.resource-primary a')).toHaveCount(0)
 expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
})
test('keyboard-operated reading order model contrasts wrong order with clean list',async({page})=>{
 const lab=await open(page,'design-reading-order'),r=lab.getByRole('status')
 const next=lab.getByRole('button',{name:'Следующий элемент'})
 await next.focus()
 await page.keyboard.press('Enter')
 await expect(r).toContainText('1 из 5: Покажи')
 await page.keyboard.press('Enter')
 await expect(r).toContainText('Декор')
 await lab.getByRole('button',{name:'Вариант Б',exact:true}).click()
 await next.focus()
 for(const expected of ['Заголовок: Как встретить гостя','Проверь имя','Покажи','Проводи в кабинет','Инструкция закончилась']){
   await page.keyboard.press('Enter')
   await expect(r).toContainText(expected)
 }
 await expect(page.locator('.resource-primary a')).toHaveCount(0)
 expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
})

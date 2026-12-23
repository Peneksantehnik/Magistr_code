import {test,expect} from '@playwright/test';
import {readFileSync} from 'node:fs';
const stem='public-content/courses/pc-user/materials/pc-user-0110/reading-table-';
test('Data Detective original stays; both usable Excel workbooks download verbatim',async({page})=>{
 await page.goto('./#/material/pc-user/data-detective-read-table')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://mentoraforge.com/free-resources/kids-academy/games/data-detective/index.html')
 await expect(page.getByText(/она пропадает со второго вопроса/)).toBeVisible()
 for(const [label,variant] of [['заготовку','starter'],['пример','example']]){
  const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:`Скачать ${label} «Настольный клуб» (.xlsx)`,exact:true}).click()])
  expect(readFileSync(await d.path())).toEqual(readFileSync(stem+variant+'.xlsx'))
 }
})

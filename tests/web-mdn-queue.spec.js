import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
const dom='public-content/courses/web-development/materials/web-development-6202/'
for(const width of [375,1280])test('Web Arrays and Loops: original MDN links, guest guide, and offline queue at '+width,async({page})=>{
 await page.setViewportSize({width,height:820})
 await page.goto('./#/material/web-development/mdn-array-indices')
 await expect(page.getByText('нажми первую Play',{exact:false})).toBeVisible()
 await expect(page.getByRole('link',{name:'Открыть упражнение'})).toHaveAttribute('href',/Test_your_skills\/Arrays$/)
 const [dl]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать офлайн-тренажёр (.zip)',exact:true}).click()])
 const dlPath=await dl.path()
 expect(readFileSync(dlPath)).toEqual(readFileSync(dom+'museum-queue-offline.zip'))
 expect(execFileSync('unzip',['-p',dlPath,'museum-queue.html'])).toEqual(readFileSync(dom+'museum-queue.html'))
 const [run]=await Promise.all([page.waitForEvent('popup'),page.getByRole('link',{name:'Открыть «Очередь музея»',exact:true}).click()])
 await expect(run.getByRole('heading',{name:'Очередь музея'})).toBeVisible()
 await run.getByRole('button',{name:'Переименовать индексы 0 и 1'}).click()
 await run.getByRole('button',{name:'Вставить экскурсию первой'}).click()
 await run.getByRole('button',{name:'Показать списком'}).click()
 await expect(run.locator('#output li')).toHaveText(['Экскурсия','Атлас','Комета','Робот'])
 await run.getByRole('button',{name:'Проверить пустой массив'}).click()
 await expect(run.locator('#output li')).toHaveCount(0)
 await run.close()
 await page.goto('./#/material/web-development/mdn-loop-list')
 await expect(page.getByText('Найди Loops 1 и нажми первую Play',{exact:false})).toBeVisible()
 await expect(page.getByRole('link',{name:'Открыть упражнение'})).toHaveAttribute('href',/Test_your_skills\/Loops$/)
})

import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
test('word training links the native existing worksheet and preserves the guest quiz',async({page})=>{
 await page.goto('./#/material/pc-user/urokdesk-text-edit')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://urokdesk.ru/practice/tekstovye-dokumenty-7-klass/')
 await expect(page.getByText(/отступ первой строки 1 см/)).toBeVisible()
 const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать «Практика по Word» (.docx)',exact:true}).click()])
 expect(readFileSync(await d.path())).toEqual(readFileSync('public-content/lesson-packs/pc-04/17/word-17-practice.docx'))
})

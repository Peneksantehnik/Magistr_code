import {test,expect} from '@playwright/test'
test('PC Builder describes actual seven-part Junior completion',async({page})=>{
 await page.goto('./#/material/pc-user/pc-builder-academy-parts')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://pcbuilderacademy.com/')
 await expect(page.getByText(/При 7\/7 нажми Power/)).toBeVisible()
 await expect(page.getByText(/Появилось «IT’S ALIVE!»/)).toBeVisible()
 await page.getByText('Язык и условия доступа',{exact:true}).click()
 await expect(page.getByText(/Викторина, Advanced и доступ из школьной сети не проверены/)).toBeVisible()
})
test('PC Bézier describes actual house closure and first arc',async({page})=>{
 await page.goto('./#/material/pc-user/bezier-game-pen')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://bezier.method.ac/')
 await expect(page.getByText(/пройди углы с Shift/)).toBeVisible()
 await expect(page.getByText(/Контур домика замкнулся/)).toBeVisible()
 await page.getByText('Язык и условия доступа',{exact:true}).click()
 await expect(page.getByText(/Остальная окружность, следующие этапы/)).toBeVisible()
})

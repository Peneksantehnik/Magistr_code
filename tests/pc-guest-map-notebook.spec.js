import {test,expect} from '@playwright/test'
test('Markmap has browser demo and explicit offline CLI',async({page})=>{
  await page.goto('./#/material/pc-user/tool-markmap-offline-plan')
  await expect(page.getByRole('link',{name:'Попробовать в браузере',exact:true})).toHaveAttribute('href','https://markmap.js.org/')
  await page.getByText('Подсказка или усложнение',{exact:true}).click()
  await expect(page.getByText(/npx --yes @markmap\/cli@1\.1\.2/)).toBeVisible()
})
test('JupyterLite explains Markdown and the two verified runs',async({page})=>{
  await page.goto('./#/material/pc-user/tool-python-browser-notebook')
  await page.getByText('Подсказка или усложнение',{exact:true}).click()
  await expect(page.getByText(/Insert a cell above/)).toBeVisible()
  await page.getByText('Язык и условия доступа',{exact:true}).click()
  await expect(page.getByText(/показало 34 2.*37 3/)).toBeVisible()
})

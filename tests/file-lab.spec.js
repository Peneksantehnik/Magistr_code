import {test,expect} from '@playwright/test'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

test('file exercises work without signup, file access or outside scripts',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:390,height:844})
  await page.goto('./#/material/pc-user/find-the-file-path')
  const visit=async name=>page.getByRole('button',{name,exact:true}).click()
  const status=page.locator('[data-file-status]')
  await visit('Фотографии')
  await visit('Афиша.jpg')
  await expect(status).toContainText('другой файл')
  await visit('На уровень вверх')
  await visit('Проекты')
  await visit('Медиастудия')
  await visit('Афиша.png')
  await expect(status).toContainText('Найдено: Кабинет → Проекты → Медиастудия → Афиша.png')
  await expect(page.locator('.resource-primary a')).toHaveCount(0)
  await page.goto('./#/material/pc-user/willow-file-type-purpose')
  await visit('logo.png')
  await expect(status).toContainText('Не тот тип')
  for(const [request,file] of [['Таблица','attendance.csv'],['Эмблема','logo.png'],['Черновик','draft.txt']]){
    await visit(request)
    await visit(file)
    await expect(status).toContainText('Подходит.')
  }
  expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
})

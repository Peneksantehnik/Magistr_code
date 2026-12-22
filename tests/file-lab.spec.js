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
  const progress=page.locator('[data-file-progress]')
  await expect(progress).toHaveText('Решено: 0 из 3.')
  await visit('logo.png')
  await expect(status).toContainText('Не тот тип')
  await expect(progress).toHaveText('Решено: 0 из 3.')
  for(const [request,file,n,why] of [
    ['Таблица','attendance.csv',1,'CSV хранит табличные данные'],
    ['Эмблема','logo.png',2,'из одного имени нельзя узнать'],
    ['Черновик','draft.txt',3,'TXT хранит простой текст']
  ]){
    await visit(request)
    await expect(page.getByRole('button',{name:request,exact:true})).toHaveAttribute('aria-pressed','true')
    await visit(file)
    await expect(status).toContainText(why)
    await expect(progress).toHaveText('Решено: '+n+' из 3.')
    if(n===3) await expect(status).toContainText('Все три задачи решены')
    await visit(file)
    await expect(progress).toHaveText('Решено: '+n+' из 3.')
  }
  await visit('Таблица')
  await expect(status).toHaveText('Эта задача уже решена. Можно повторить.')
  await visit('draft.txt')
  await expect(progress).toHaveText('Решено: 3 из 3.')
  expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
})

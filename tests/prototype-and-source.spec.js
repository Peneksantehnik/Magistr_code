import {test,expect} from '@playwright/test'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
import {readFileSync} from 'node:fs'

test('a guest can compare both Design paths and Unity links describe what actually opens',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:390,height:844})
  const m=JSON.parse(readFileSync('public-content/data/materials.json'))
  const card=id=>m.find(x=>x.id===id)
  const open=id=>{const a=card(id);return page.goto('./#/material/'+a.courseId+'/'+a.slug)}
  await open('design-7301')
  const go=name=>page.getByRole('button',{name,exact:true}).click()
  await go('Записаться');await go('Назад')
  await expect(page.locator('[data-prototype-status]')).toHaveText('Афиша. Новая запись не подтверждена.')
  await go('Записаться');await go('Подтвердить')
  await expect(page.getByRole('heading',{name:'Запись подтверждена',exact:true})).toBeVisible()
  await expect(page.locator('.resource-primary a')).toHaveCount(0)
  await open('unity-development-7707')
  await expect(page.getByRole('link',{name:'Посмотреть исходную сцену'})).toHaveAttribute('href',card('unity-development-7707').demo.url)
  await open('unity-development-8101')
  await expect(page.getByRole('link',{name:'Открыть руководство'})).toHaveAttribute('href',card('unity-development-8101').demo.url)
})

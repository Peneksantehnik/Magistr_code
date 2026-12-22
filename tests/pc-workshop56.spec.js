import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import cfg from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
test('PC 56 direct workbooks and intact fallback archives',async({page})=>{
 const prefix='lesson-packs/pc-12/56/'
 await page.route(cfg.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
 await page.setViewportSize({width:390,height:844})
 await page.goto('./#/course/pc-user/lesson/pc-user-drive-1HgdefnWD_adj1mla5HDLdK_9320nyg2v?section=projects')
 const p=page.locator('[data-lesson-disclosure=group-projects] .practice-card')
 await p.locator(':scope > summary').click()
 const download=async(label,name)=>{
  const link=p.getByRole('link',{name:label,exact:true})
  const [file]=await Promise.all([page.waitForEvent('download'),link.click()])
  const filename=await file.path()
  expect(readFileSync(filename)).toEqual(readFileSync('public-content/'+prefix+name))
  return filename
 }
 await expect(p.locator('a[download]').first()).toHaveAttribute('href',prefix+'workshop-starter.xlsx')
 const a=await download('Скачать заготовку мастерской (.xlsx)','workshop-starter.xlsx')
 const b=await download('Скачать рабочий пример мастерской (.xlsx)','workshop-example.xlsx')
 const x=await download('Скачать стартовый комплект','project-starter.zip')
 const y=await download('Скачать полный комплект (.zip)','project-solutions.zip')
 expect(execFileSync('unzip',['-p',x,'starter/workshop-starter.xlsx'])).toEqual(readFileSync(a))
 expect(execFileSync('unzip',['-p',y,'solution/workshop-example.xlsx'])).toEqual(readFileSync(b))
 expect(execFileSync('unzip',['-p',x,'starter/workshop.csv'],{encoding:'utf8'})).toContain('Фото;25')
 expect(execFileSync('unzip',['-p',y,'solution/Проверочные-сценарии.txt'],{encoding:'utf8'})).toContain('Подходящих занятий нет')
 await download('Скачать условие','project.md')
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390)
})

import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import cfg from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const packs=JSON.parse(readFileSync('public-content/lesson-packs/pc-06.json','utf8')).lessons
for(const [n,id] of [[27,'pc-user-drive-1cBYvzArVBI74GYgotgtYe2mCUOnRC9Lo'],[28,'pc-user-drive-1vsXzGQNnp92oz4MKJ0OgZ3E6zDXKxus1']]){
 test('PC Excel '+n+' direct solution and ZIP use the same workbook and exact procedure',async({page})=>{
  await page.route(cfg.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:390,height:844})
  await page.goto('./#/course/pc-user/lesson/'+id+'?section=projects')
  const folder='lesson-packs/pc-06/'+n+'/',project=page.locator('[data-lesson-disclosure=group-projects] .practice-card').first()
  await project.locator(':scope > summary').click()
  const download=async(label,path)=>{
   const link=project.getByRole('link',{name:label,exact:true})
   await expect(link).toHaveAttribute('href',path)
   const [file]=await Promise.all([page.waitForEvent('download'),link.click()])
   const local=await file.path()
   expect(readFileSync(local)).toEqual(readFileSync('public-content/'+path))
   return local
  }
  await download('Скачать заготовку проекта (.xlsx)',folder+'excel-'+n+'-project.xlsx')
  const solved=await download('Скачать готовый пример (.xlsx)',folder+'excel-'+n+'-solved.xlsx')
  const zip=await download('Скачать пример и инструкцию (.zip)',folder+'project-solutions.zip')
  expect(execFileSync('unzip',['-p',zip,'excel-'+n+'-solved.xlsx'])).toEqual(readFileSync(solved))
  const solution=packs[id].projects[0].solution
  expect(execFileSync('unzip',['-p',zip,'README.md'],{encoding:'utf8'})).toContain(solution)
  await project.locator('.practice-answer > summary').click()
  await expect(project.locator('.practice-answer')).toContainText(n===27?'D11=1650':'Север 119')
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390)
 })
}

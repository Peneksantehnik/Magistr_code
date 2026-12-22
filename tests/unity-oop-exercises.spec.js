import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const rows=[
 [52,'unity-development-drive-1XfkbDhGuTf-Np2MuXTaemmRVPanR-g0m','11'],
 [53,'unity-development-drive-1EFE_Nhoe0QqvmB9l2GvRnuqgZ2nPt4m9','11'],
 [54,'unity-development-drive-1JRb1SpFhDyGmmYmjTM5KN8Q9rMNzbQzi','11'],
 [55,'unity-development-drive-15vnSb7LDYEWjqJK7HCgqKS47IT0ez_vW','11'],
]
for(const [n,id,block] of rows){
 test('Unity OOP exercises match actual C# models '+n,async({page})=>{
  const pack=JSON.parse(readFileSync('public-content/lesson-packs/unity-'+block+'.json','utf8')).lessons[id]
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.goto('./#/course/unity-development/lesson/'+id)
  for(const key of ['tasks','extra']){
    const group=page.locator('[data-lesson-disclosure="group-'+key+'"]')
    if(await group.getAttribute('open')===null)await group.locator(':scope > summary').click()
    const expected=pack[key],cards=group.locator('[data-lesson-disclosure^=card-'+key+'-]')
    await expect(cards).toHaveCount(expected.exercises.length)
    for(const [i,item] of expected.exercises.entries()){
      const card=cards.nth(i)
      await expect(card.locator(':scope > summary')).toContainText(item.title)
      await card.locator(':scope > summary').click()
      await expect(card.locator('.practice-content').first()).toContainText('Как проверить:')
      await card.locator('.practice-answer > summary').click()
      await expect(card.locator('.practice-answer .markdown')).toContainText(item.solution)
    }
    const [download]=await Promise.all([page.waitForEvent('download'),group.getByRole('link',{name:'Скачать решения',exact:true}).click()])
    const file=await download.path()
    expect(readFileSync(file)).toEqual(readFileSync('public-content/'+expected.solutionPath))
    for(const [i,item] of expected.exercises.entries()){
      expect(execFileSync('unzip',['-p',file,String(i+1).padStart(2,'0')+'-Решение.md'],{encoding:'utf8'})).toContain(item.solution)
    }
    const [conditions]=await Promise.all([page.waitForEvent('download'),group.getByRole('link',{name:'Скачать все задания',exact:true}).click()])
    expect(readFileSync(await conditions.path())).toEqual(readFileSync('public-content/'+expected.taskPath))
  }
 })
}

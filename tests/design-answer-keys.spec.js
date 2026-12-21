import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const rows=[
  ['Введение в дизайн','design-01','design-drive-1Cl2eSAvn50gk-sQPzo91fCVEVt5OmFse',[1,2,4,5,7],[1,2,3]],
  ['Основы композиции','design-01','design-drive-1i0p493Fb1Q28KsUHgEAdJE11Jz4KehZk',[1,2,3,5,7,8],[1,4]],
  ['Основы типографики','design-01','design-drive-1yieCuyZm1f6tTr2R2Xr4VWqJ0upzR2ZV',[2,3,4,5,6,8],[1,4]],
  ['Создание сайта по макету','design-06','design-drive-14_b80hFEZfBaH93Lrne0DH-3LwnnhpbA',[3,4,5,6,8],[2,3,4]],
]
for(const [topic,pack,id,main,extra] of rows){
  test('Design answer keys: '+topic,async({page})=>{
    const manifest=JSON.parse(readFileSync('public-content/lesson-packs/'+pack+'.json','utf8')).lessons[id]
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.setViewportSize({width:390,height:844})
    await page.goto('./#/course/design/lesson/'+id)
    const download=async(group,label,path)=>{
      const [file]=await Promise.all([page.waitForEvent('download'),group.getByRole('link',{name:label,exact:true}).click()])
      const local=await file.path()
      expect(readFileSync(local)).toEqual(readFileSync('public-content/'+path))
      return local
    }
    for(const [section,items] of [['tasks',main],['extra',extra]]){
      const group=page.locator('[data-lesson-disclosure="group-'+section+'"]')
      if(await group.getAttribute('open')===null)await group.locator(':scope > summary').click()
      const defs=manifest[section]
      expect(items.length).toBeGreaterThan(0)
      const zip=await download(group,'Скачать решения',defs.solutionPath)
      await download(group,'Скачать все задания',defs.taskPath)
      for(const i of items){
        const def=defs.exercises[i-1]
        const card=group.locator('.practice-card[data-lesson-disclosure]').filter({has:page.getByText(def.title,{exact:true})})
        await card.locator(':scope > summary').click()
        const answer=card.locator('.practice-answer')
        await expect(answer.locator('.markdown')).toBeHidden()
        await answer.locator(':scope > summary').click()
        await expect(answer.locator('.markdown')).toHaveText(def.solution)
        const member=String(i).padStart(2,'0')+'-Решение.md'
        expect(execFileSync('unzip',['-p',zip,member],{encoding:'utf8'})).toContain(def.solution)
        if(id.includes('14_b80')&&section==='tasks'&&i===8){
          expect([...('12 минут')].length).toBe(8)
          await expect(answer).toContainText('Это 8 знаков')
        }
      }
    }
  })
}

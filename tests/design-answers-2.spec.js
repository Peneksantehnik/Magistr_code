import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const rows=[["design-06/28", "design-06", "design-drive-1RqLOpuY69K-kbViEuCvZlS9ZXdHP3ecO", [1, 4, 6, 7], [2, 3, 4]], ["design-06/29", "design-06", "design-drive-1sb4nlS5QZIayWJ-zcx82T5Lo9YtZNcK4", [1, 3, 5], [2, 3, 4]], ["design-07/31", "design-07", "design-drive-1MLXVYcQoaCqgaSei2g5uyxMFytoInC09", [2, 3, 4], [4]], ["design-07/32", "design-07", "design-drive-1mpFMb2foiYs5o1tq3odBQc6p7SgnDPZo", [1, 6, 8], [2, 4]], ["design-07/33", "design-07", "design-drive-12GI5renLih3KEL56eXuMuVqGAnfSzZOn", [3, 4, 5, 7], [2, 4]], ["design-07/34", "design-07", "design-drive-1PAeRFwx80gdHli5qZ_cmwoTLk7ovPFsr", [1, 3, 5, 8], [3, 4]]]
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
        if(def.solution.startsWith('1) ')){
          await expect(answer.locator('.markdown ol li')).toHaveText(def.solution.split('\n').map(s=>s.replace(/^\d+\) /,'')))
        }else await expect(answer.locator('.markdown')).toHaveText(def.solution)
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

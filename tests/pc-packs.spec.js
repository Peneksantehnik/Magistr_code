import {test,expect} from '@playwright/test'
import {readFileSync,readdirSync} from 'node:fs'
import config from '../src/sheet-config.json' with {type:'json'}
import directDownloads from '../src/lesson-downloads.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const dir='public-content/lesson-packs/'
const blockNames=readdirSync(dir).filter(n=>/^pc-\d\d\.json$/.test(n)).sort()
for(const name of blockNames) {
  test('PC '+name+' has solutions and downloads in all lesson sections',async({page})=>{
    const pack=JSON.parse(readFileSync(dir+name,'utf8')).lessons
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.setViewportSize({width:390,height:844})
    const errors=[]
    page.on('pageerror',e=>errors.push(String(e)))
    for(const [id,p] of Object.entries(pack)) {
      await page.goto('./#/course/pc-user/lesson/'+id)
      await expect(page.getByRole('link',{name:'Открыть папку',exact:true})).toHaveAttribute('href',new RegExp(id.slice('pc-user-drive-'.length)))
      const groups=[['tasks',p.tasks.exercises],['extra',p.extra.exercises],['projects',p.projects]]
      for(const [type,items] of groups){
        const group=page.locator('[data-lesson-disclosure=group-'+type+']')
        await group.locator(':scope > summary').click()
        const cards=group.locator('[data-lesson-disclosure^=card-'+type+'-]')
        await expect(cards).toHaveCount(items.length)
        for(const [i,item] of items.entries()){
          const card=cards.nth(i)
          await expect(card.locator(':scope > summary')).toContainText(item.title)
          await card.locator(':scope > summary').click()
          await expect(card.locator('.practice-content').first()).toContainText('Как проверить:')
          const solution=card.locator('.practice-answer')
          await solution.locator(':scope > summary').click()
          await expect(solution.locator('.markdown')).toBeVisible()
          expect((await solution.locator('.markdown').innerText()).trim()).not.toBe('')
        }
      }
      const direct=directDownloads[id]
      const paths=[direct?.practice??p.tasks.taskPath,direct?.extra??direct?.practice??p.extra.taskPath,
        p.tasks.solutionPath,p.extra.solutionPath,
        ...(direct?[direct.project,direct.example,...(direct.practice?[]:[p.projects[0].taskPath])]:[p.projects[0].taskPath,p.projects[0].projectPath,p.projects[0].starterPath])].filter(Boolean)
        .filter((p,i,all)=>all.indexOf(p)===i)
      for(const path of paths){
        await expect(page.locator('a[href="'+path+'"]')).toHaveCount(path===direct?.practice&&!direct?.extra?2:1)
        const r=await page.request.get(path)
        expect(r.ok(),path).toBe(true)
        expect((await r.body()).equals(readFileSync('public-content/'+path)),path).toBe(true)
      }
      const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth)
      expect(overflow).toBeLessThanOrEqual(1)
    }
    expect(errors).toEqual([])
  })
}

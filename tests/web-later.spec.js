import {test, expect} from '@playwright/test'
import {mkdtempSync, readdirSync, readFileSync, rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {pathToFileURL} from 'node:url'
import {execFileSync} from 'node:child_process'
const dir = 'public-content/lesson-packs'
const blocks = readdirSync(dir).filter(name=>/^web-0[2-8]\.json$/.test(name))
const fixtures=Object.fromEntries(blocks.flatMap(name=>Object.entries(JSON.parse(readFileSync(join(dir,name),'utf8')).lessons)))
const config=JSON.parse(readFileSync('src/sheet-config.json','utf8'))
const native=JSON.parse(readFileSync('src/native-project-downloads.json','utf8'))
for(const [id,{tasks,extra,projects}] of Object.entries(fixtures)){
  test(`${id} renders all cards and has working downloads and local HTML`, async({page})=>{
    const n=id.split('-').at(-1)
    const csv=['Курс,Урок,Раздел,Название,Ссылка на материал,Ссылка на решение,Данные ресурса',
      `Веб-разработка,${n},Задания,Практические задания,https://example.test/task,https://example.test/answer,`].join('\n')
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:csv}))
    await page.goto('./#/course/web-development/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure="group-tasks"]')
    await expect(page.locator('.practice-group > summary')).toHaveText(extra?['Задания','Доп. задания','Проекты']:['Задания'])
    await group.locator(':scope > summary').click()
    const cards=group.locator('[data-lesson-disclosure^=card-tasks-]')
    await expect(cards).toHaveCount(tasks.exercises.length)
    await expect(cards.locator(':scope > summary span')).toHaveText(tasks.exercises.map(x=>x.title))
    await cards.first().locator(':scope > summary').click()
    await expect(cards.first().getByText('Проверка:',{exact:true})).toBeVisible()
    await cards.first().locator('.practice-answer summary').click()
    const answer=cards.first().locator('.practice-answer .markdown')
    await expect(answer).toBeVisible()
    const htmlInAnswer=answer.locator('pre code.language-html').first()
    if(extra && await htmlInAnswer.count()){
      expect((await htmlInAnswer.textContent()).trim().split('\n').length).toBeGreaterThan(5)
      expect(await htmlInAnswer.evaluate(el=>getComputedStyle(el.parentElement).whiteSpace)).toBe('pre')
    }
    await expect(group.locator('.sheet-list')).toHaveCount(0)
    // This offline supplement is linked from all four lessons, never mixed into their core work.
    if(['18','31','33','36'].includes(n)){
      const resourceTab=page.getByRole('link',{name:'Доп. материалы',exact:true})
      await resourceTab.click()
      const faq=page.getByRole('link',{name:'FAQ, который работает и без мыши',exact:true})
      await expect(faq).toBeVisible()
      await expect(faq).toHaveAttribute('href','#/material/web-development/fm-faq-keyboard')
      await page.getByRole('link',{name:'Практика',exact:true}).click()
      if(!await group.locator(':scope > summary').evaluate(e=>e.parentElement.open))await group.locator(':scope > summary').click()
    }
    for(const [label,suffix] of [['Скачать все задания','.md'],['Скачать решения','.zip']]){
      const href=await group.getByRole('link',{name:label==='Скачать проект'?/^Скачать (?:проект|описание проекта)$/:label,exact:true}).getAttribute('href')
      const resource=await page.request.get(new URL(href,page.url()).href)
      expect(resource.ok()).toBe(true)
      if(suffix==='.md')expect(await resource.text()).toContain('## Практические задания')
      else expect((await resource.body()).subarray(0,2).toString()).toBe('PK')
    }
    for(const [section,rows,labels] of [
      ['extra',extra?.exercises,['Скачать все задания','Скачать решения']],
      ['projects',projects,native[id]?[...Object.values(native[id]).flat().map(asset=>asset.label),'Скачать условие',['13','37'].includes(n)?'Скачать описание проекта':'Скачать полный комплект (.zip)']:['Скачать задание','Скачать проект']]
    ]){
      if(!rows)continue
      const group=page.locator('[data-lesson-disclosure="group-'+section+'"]')
      await group.locator(':scope > summary').click()
      const cards=group.locator('.practice-card')
      await expect(cards).toHaveCount(rows.length)
      await expect(cards.locator(':scope > summary span')).toHaveText(rows.map(x=>x.title))
      for(const card of await cards.all()){
        await card.locator(':scope > summary').click()
        await card.locator('.practice-answer summary').click()
        await expect(card.locator('.practice-answer .markdown')).toBeVisible()
      }
      for(const label of labels){
        const href=await group.getByRole('link',{name:label==='Скачать проект'?/^Скачать (?:проект|описание проекта)$/:label,exact:true}).getAttribute('href')
        const response=await page.request.get(new URL(href,page.url()).href)
        expect(response.ok()).toBe(true)
        expect(await response.body()).toEqual(readFileSync('public-content/'+href.replace(/^\.\//,'')))
      }
    }
    const root=mkdtempSync(join(tmpdir(),'magistr-web-later-'))
    const errors=[]
    const outside=[]
    page.on('pageerror',e=>errors.push(String(e)))
    try{
      execFileSync('python3',['-m','zipfile','-e',join('public-content',tasks.solutionPath),root])
      await page.unroute(config.csv)
      await page.route(/^https?:/,r=>{outside.push(r.request().url());return r.abort()})
      const html=readdirSync(root,{recursive:true}).filter(x=>x.endsWith('.html')).sort()
      for(const path of html){
        await page.goto(pathToFileURL(join(root,path)).href)
        await expect(page.locator('body')).toBeAttached()
        expect(await page.title()).not.toBe('')
      }
      expect(errors).toEqual([])
      expect(outside).toEqual([])
    }finally{rmSync(root,{recursive:true,force:true})}
  })
}

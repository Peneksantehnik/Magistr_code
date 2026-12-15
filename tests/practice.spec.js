import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
const root=process.env.CHECK_DIST||'dist'
const allowed=JSON.parse(readFileSync("src/runner/practice.json"))
const tasks=JSON.parse(readFileSync(root+'/practice/index.json'))
const groups=[...new Set(tasks.map(t=>t.lessonId))]
const lessons=JSON.parse(readFileSync('public-content/data/lessons.json'))
const materials=JSON.parse(readFileSync('public-content/data/materials.json'))
const url=id=>'./#/lesson/python/'+encodeURIComponent(id)

test('Each practice program runs through the lesson controls',async({page})=>{
  test.setTimeout(1200000)
  const errors=[]
  page.on('pageerror',e=>errors.push(String(e)))
  await page.goto(url(groups[0]))
  await expect(page.getByRole('tab',{name:'Задания',exact:true})).toHaveAttribute('aria-selected','true')
  for(const id of groups){
    const rows=tasks.filter(t=>t.lessonId===id)
    const programs=rows.filter(t=>t.mode==='console'&&(process.env.CANDIDATES||allowed[t.id]))
    const result=await page.evaluate(async rows=>{
      async function wait(fn,timeout=5000){
        const deadline=Date.now()+timeout
        while(!fn()&&Date.now()<deadline)await new Promise(r=>setTimeout(r,25))
      }
      for(const row of rows){
        location.hash='/lesson/python/'+encodeURIComponent(row.lessonId)+'/'+row.id
        await wait(()=>document.getElementById(row.id)?.open)
        const el=document.getElementById(row.id)
        if(!el?.open||!el.querySelector('.statement').textContent.includes(row.statement))return [row.id,'statement']
        if(Boolean(el.querySelector('.start'))!==row.runs)return [row.id,'run availability']
        if(row.runs){
          el.querySelector('.demo-fold').open=true
          // Let the disclosure's toggle event settle before runtime starts.
          await new Promise(r=>setTimeout(r,30))
          el.querySelector('.start').click()
          const status=el.querySelector('[role=status]')
          await wait(()=>!el.querySelector('.start').hidden,70000)
          const actual=el.querySelector('.output').textContent.replace(/\n$/,'')
          if(status.textContent!=='Выполнено'||actual!==row.expected)return [row.id,status.textContent,actual,row.expected]
        }
      }
      return []
    },rows.map(row=>({...row,runs:programs.includes(row)})))
    console.log(id,programs.length,result)
    expect(result).toEqual([])
  }
  expect(errors).toEqual([])
})

test('Practice direct links, filters, source, copy, collections and responsive layout',async({page,context})=>{
  test.setTimeout(180000)
  await context.grantPermissions(['clipboard-write','clipboard-read'])
  await page.goto('./#/catalog')
  await page.fill('input[name=q]','СИМУЛЯТОР банкомата')
  await page.selectOption('[name=scope]','ordinary')
  await expect(page.locator('.empty')).toBeVisible()
  await page.selectOption('[name=scope]','strong')
  await page.check('[name=run]')
  await page.locator('.matches a').click()
  const t=tasks.find(t=>t.title==='Симулятор банкомата')
  expect(page.url()).toContain('/'+t.id)
  await page.reload()
  const el=page.locator('#'+t.id)
  await expect(el.locator('.problem')).toBeVisible()
  await el.locator('[data-copy=task]').click()
  await expect.poll(()=>page.evaluate(()=>navigator.clipboard.readText())).toContain(t.statement)
  await el.getByText('Решение',{exact:true}).click()
  const source=readFileSync(root+'/'+t.folder+t.id+'.py','utf8')
  await expect(el.locator('code')).toHaveText(source)
  await el.locator('[data-copy=code]').click()
  await expect.poll(()=>page.evaluate(()=>navigator.clipboard.readText())).toBe(source)
  for(const a of await el.locator('a[download]').all()){
    const path=await a.getAttribute('href')
    const [download]=await Promise.all([page.waitForEvent('download'),a.click()])
    expect(readFileSync(await download.path()).equals(readFileSync(root+'/'+path))).toBe(true)
  }
  for(const width of [1440,1280,768,390,320]){
    await page.setViewportSize({width,height:800})
    expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
  }
  await page.goBack()
  await expect(page.locator('[name=scope]')).toHaveValue('strong')
  await page.goto('./#/course/python')
  for(const l of lessons){
    const hasTasks=tasks.some(t=>t.lessonId===l.id)
    const extras=materials.filter(m=>m.lessonIds.includes(l.id))
    const path=url(l.id).slice(2)
    if(!hasTasks&&!extras.length)continue
    await page.goto('./'+path)
    await expect(page.locator('h1')).toContainText(l.title)
    await expect(page.locator('.lesson-part')).not.toHaveCount(0)
    await expect(page.locator('.lesson-materials .material-name')).toHaveCount(extras.length)
    await expect(page.locator('.exercise,.runner')).toHaveCount(0)
    const tabs=page.getByRole('tab')
    for(const tab of await tabs.all()){
      await tab.click()
      await expect(tab).toHaveAttribute('aria-selected','true')
      await expect(page.getByRole('tabpanel')).toHaveCount(1)
      expect(await page.evaluate(()=>document.documentElement.scrollWidth),l.id).toBeLessThanOrEqual(320)
    }
    expect(await page.evaluate(()=>document.documentElement.scrollWidth),l.id).toBeLessThanOrEqual(320)
  }
})

test('Lesson tabs: direct downloads, opt-in preview and mobile touch',async({browser})=>{
  const ctx=await browser.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true})
  const page=await ctx.newPage()
  const base=process.env.SITE_URL||'http://127.0.0.1:4173/magistr-code-library/'
  await page.goto(new URL(url('python-lesson-13'),base).href)
  const ordinary=page.getByRole('tab',{name:'Задания',exact:true})
  const advanced=page.getByRole('tab',{name:'Доп. задания',exact:true})
  await expect(ordinary).toHaveAttribute('aria-selected','true')
  await expect(page.getByRole('tab',{name:'Проекты',exact:true})).toHaveCount(0)
  await expect(page.getByRole('tabpanel').getByRole('link')).toHaveCount(2)
  await expect(page.getByRole('dialog')).toBeHidden()
  await page.getByRole('button',{name:'Просмотреть файл'}).tap()
  await expect(page.getByRole('dialog')).toBeVisible()
  await expect(page.locator('dialog .file-content')).toContainText('От единицы до N')
  await page.getByRole('button',{name:'Закрыть'}).tap()
  for(const tab of [ordinary,advanced]){
    await tab.tap()
    for(const link of await page.getByRole('tabpanel').getByRole('link').all()){
      const path=await link.getAttribute('href')
      const [file]=await Promise.all([page.waitForEvent('download'),link.tap()])
      expect(readFileSync(await file.path())).toEqual(readFileSync(root+'/'+path))
    }
  }
  await advanced.press('ArrowLeft')
  await expect(ordinary).toBeFocused()
  await expect(ordinary).toHaveAttribute('aria-selected','true')
  await page.getByRole('tab',{name:'Ресурсы',exact:true}).tap()
  await expect(page.getByRole('link',{name:'Loop Factory: условие завершения'})).toBeVisible()
  const project=materials.find(m=>m.id==='python-0104')
  await page.goto(new URL(url(project.earliestLessonId),base).href)
  await page.getByRole('tab',{name:'Проекты',exact:true}).tap()
  const projectRow=page.getByRole('tabpanel').getByRole('listitem').filter({hasText:project.title})
  const [projectFile]=await Promise.all([
    page.waitForEvent('download'),projectRow.getByRole('link',{name:'Скачать проект'}).tap()
  ])
  const projectZip=project.downloadFiles.find(path=>path.endsWith('.zip'))
  expect(readFileSync(await projectFile.path())).toEqual(readFileSync(root+'/'+projectZip))
  await projectRow.getByRole('link',{name:'Запустить демо'}).tap()
  await expect(page.locator('#status')).toHaveText('Выполнено',{timeout:65000})
  await ctx.close()
})

test('Custom stdin, incomplete input, restart, stop and page exit',async({page})=>{
  test.setTimeout(200000)
  await page.goto(url('python-lesson-13')+'/py-13-09')
  const row=page.locator('#py-13-09')
  await row.getByText('Демонстрация',{exact:true}).click()
  await row.locator('.start').click()
  await row.locator('.stop').click()
  await expect(row.locator('[role=status]')).toHaveText('Остановлено')
  for(const [input,text] of [['8\n4','Добавьте'],['5\n5','Выполнено'],['2\n4\n2','Выполнено']]){
    await row.locator('textarea').fill(input)
    await row.locator('.start').click()
    await expect(row.locator('[role=status]')).toContainText(text,{timeout:65000})
  }
  await expect(row.locator('.output')).toHaveText('меньше\nугадано 2')
  await page.locator('.brand').click()
  await expect.poll(()=>page.workers().length).toBe(0)
})

test('Already published demos accept input and bounded parameters',async({page})=>{
  test.setTimeout(500000)
  for(const [id,value,expected] of [
    [21,'120 4\nq','30 коп.'],[22,'541\nq','рейсов нет'],[117,'100 1','теория'],
    [118,'0.01','Малый угол'],[135,'28 50','50 темно'],[136,'2 0','локоть'],[141,'150 1','Всего: 150'],
    [103,null,'Дело раскрыто'],[104,null,'Семь дней пройдены'],[105,null,'Гербарий собран'],
    [106,null,'29: Тренировка'],[108,null,'[1, 97] простое'],[109,null,'21/36'],
    [122,null,'Старт\nПауза\nСтарт'],[123,null,'6174'],[125,null,'2 2 2'],[126,null,'1 2'],
    [149,null,'Python 16:00'],[152,null,'stop 1']
  ]){
    const m=materials.find(m=>m.id==='python-'+String(id).padStart(4,'0'))
    await page.goto('./#/material/python/'+m.slug)
    if(value!==null)await page.locator('textarea').fill(value)
    else expect(await page.locator('textarea').inputValue()).toBeTruthy()
    await page.locator('#start').click()
    await expect(page.locator('#status')).toHaveText('Выполнено',{timeout:65000})
    await expect(page.locator('#output')).toContainText(expected)
  }
})

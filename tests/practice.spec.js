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
  for(const id of groups){
    const rows=tasks.filter(t=>t.lessonId===id)
    const programs=rows.filter(t=>t.mode==='console'&&(process.env.CANDIDATES||allowed[t.id]))
    await page.goto(url(id))
    await expect(page.locator('.exercise')).toHaveCount(rows.length,{timeout:20000})
    await expect(page.locator('.start')).toHaveCount(programs.length)
    await expect(page.locator('.bundles a')).toHaveCount(4)
    if(lessons.find(l=>l.id===id).status==='provisional')await expect(page.locator('.preliminary')).toBeVisible()
    const result=await page.evaluate(async rows=>{
      for(const row of rows){
        const el=document.getElementById(row.id)
        el.querySelector('summary').click()
        if(!el.open||!el.querySelector('.statement').textContent.includes(row.statement))return [row.id,'statement']
        if(el.querySelector('.start')){
          const deadline=Date.now()+70000
          el.querySelector('.start').click()
          const status=el.querySelector('[role=status]')
          while(el.querySelector('.start').hidden&&Date.now()<deadline)await new Promise(r=>setTimeout(r,25))
          const actual=el.querySelector('.output').textContent.replace(/\n$/,'')
          if(status.textContent!=='Выполнено'||actual!==row.expected)return [row.id,status.textContent,actual,row.expected]
        }
        el.querySelector('summary').click()
      }
      return []
    },rows)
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
  await el.locator('.answer summary').click()
  const source=readFileSync(root+'/'+t.folder+t.id+'.py','utf8')
  await expect(el.locator('code')).toHaveText(source)
  await el.locator('[data-copy=code]').click()
  await expect.poll(()=>page.evaluate(()=>navigator.clipboard.readText())).toBe(source)
  for(const a of await page.locator('.bundles a, #'+t.id+' a[download]').all()){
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
    await expect(page.locator('.item')).toHaveCount(extras.length)
    expect(await page.evaluate(()=>document.documentElement.scrollWidth),l.id).toBeLessThanOrEqual(320)
  }
})

test('Custom stdin, incomplete input, restart, stop and page exit',async({page})=>{
  test.setTimeout(200000)
  await page.goto(url('python-lesson-13')+'/py-13-09')
  const row=page.locator('#py-13-09')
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

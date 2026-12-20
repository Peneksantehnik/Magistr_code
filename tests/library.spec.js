import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import guides from '../src/resource-guides.json' with {type:'json'}
import {fixtureCSV} from './sheet-fixture.js'
const sheet=JSON.parse(readFileSync('src/sheet-config.json'))
const items=JSON.parse(readFileSync('public-content/data/materials.json'))
const allowed=JSON.parse(readFileSync('src/runner/approved.json'))
const advanced=items.filter(m=>m.audience.includes('strong')).length
const levels=['','Закрепление','Практика','Углубление','Развитие','Исследование']
const url=m=>'./#/material/python/'+m.slug
const item=id=>items.find(m=>m.id.endsWith(id))
const errors=[]
test.beforeEach(async({page})=>{
  errors.length=0
  await page.route(sheet.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',
    body:fixtureCSV()}))
  page.on('pageerror',e=>errors.push(String(e)))
})
test.afterEach(()=>expect(errors).toEqual([]))

test('Home shows all course cards and opens course pages with Drive folder links',async({page})=>{
  const courses=JSON.parse(readFileSync('public-content/data/courses.json','utf8'))
  const config=JSON.parse(readFileSync('src/sheet-config.json','utf8'))
  for(const c of courses){
    await page.goto('./')
    await expect(page.locator('.library-course')).toHaveCount(courses.length)
    const card=page.locator('.library-course').filter({has:page.getByRole('heading',{name:c.title,exact:true})})
    await expect(card).toContainText(c.description)
    const open=card.getByRole('link',{name:'Открыть курс '+c.title,exact:true})
    await expect(open).toHaveAttribute('href','#/course/'+c.slug)
    if(c.id==='python')continue
    await open.click()
    await expect(page).toHaveURL(new RegExp('#/course/'+c.slug+'$'))
    await expect(page.getByRole('heading',{name:c.title,level:1})).toBeVisible()
    const program=JSON.parse(readFileSync('public-content/data/lessons.json','utf8')).filter(l=>l.courseId===c.id)
    const driveProgramCounts={'pc-user':57,design:35,'game-development':67,'unity-development':57}
    if(Object.hasOwn(driveProgramCounts,c.id)){
      expect(program).toHaveLength(driveProgramCounts[c.id])
      await expect(page.locator('.topics .entry')).toHaveCount(program.length)
      await expect(page.locator('.topics .entry').first()).toContainText(program[0].title)
      await page.locator('.topics .entry').first().click()
      await expect(page.getByRole('link',{name:'Открыть папку',exact:true})).toHaveAttribute('href',program[0].driveFolder)
      continue
    }
    if(c.id==='web-development')continue
    await expect(page.getByRole('heading',{name:'Материалы готовятся',exact:true})).toBeVisible()
    await expect(page.getByRole('link',{name:'Открыть папку на Диске',exact:true}))
      .toHaveAttribute('href','https://drive.google.com/drive/folders/'+config.courseFolders[c.id])
  }
})

test('Home, keyboard search, courses and restored catalog state',async({page})=>{
  const requests=[]
  page.on('request',r=>requests.push(r.url()))
  await page.goto('./')
  await expect(page.locator('h1')).toHaveText(/Материалы\s*к урокам\./)
  await expect(page.getByText('14+',{exact:true})).toHaveCount(0)
  await page.getByRole('link',{name:'Открыть курс Python',exact:true}).click()
  await expect(page.getByText(/^(Подтверждённые темы|Предварительные темы|14\+)$/)).toHaveCount(0)
  await expect(page.locator('.topics')).toHaveCount(1)
  await expect(page.locator('.topics .entry').first()).toContainText('Знакомство с Python')
  await expect(page.getByRole('link',{name:/Создание вирусов-имитаций/})).toBeVisible()
  await page.getByRole('link',{name:/Переменные/}).click()
  await page.locator('[data-lesson-disclosure=group-tasks]>summary').click()
  await expect(page.getByRole('region',{name:'Практические задания'})).toBeVisible()
  await page.getByRole('navigation',{name:'Материалы урока'}).getByRole('link',{name:'Доп. материалы',exact:true}).click()
  await expect(page.locator('.sheet-list li')).toHaveCount(1)
  await page.goBack()
  await page.goBack()
  await page.getByText('По категориям').click()
  await expect(page.locator('.entry')).toHaveCount(12)
  await page.locator('.entry').first().click()
  await expect(page.locator('.item')).toHaveCount(10)
  await expect(page.locator('.item h3 a[href$="/robot-stand-dispatch"]')).toBeVisible()
  await page.locator('.item h3 a').first().click()
  const external=page.locator('.block a[target=_blank]').first()
  await expect(external).toHaveAttribute('href',items[0].demo.url)
  await page.context().route('https://scriptsherlock.github.io/**',route=>route.fulfill({body:'External navigation'}))
  const [tab]=await Promise.all([page.waitForEvent('popup'), external.click()])
  await expect(tab).toHaveURL(/scriptsherlock.github.io/)
  await tab.close()
  await page.goBack()
  await expect(page.locator('[name=category]')).toHaveValue('games')
  await page.locator('.brand').click()
  const q=page.getByRole('searchbox')
  await q.fill('для сильных учеников')
  await q.press('Enter')
  await expect(page.locator('.item')).toHaveCount(advanced)
  for(const query of ['while','циклы','игра','генератор','Turtle','робот','файлы','автоматизация','тренажёр','Тренажер','роБОТ лестнице']){
    await q.fill(query)
    await q.press('Enter')
    expect(await page.locator('.item').count(),query).toBeGreaterThan(0)
  }
  await expect(page.locator('.item')).toHaveCount(1)
  await q.fill('яяяяяянеизвестное')
  await expect(page.getByText('Ничего не найдено')).toBeVisible()
  await page.getByText('Сбросить фильтры и поиск').click()
  await expect(page.locator('.item')).toHaveCount(items.length)
  await page.check('[name=strong]')
  await expect(page.locator('.item')).toHaveCount(advanced)
  await page.uncheck('[name=strong]')
  await page.check('[name=run]')
  await expect(page.locator('.item')).toHaveCount(Object.keys(allowed).length)
  await page.check('[name=tasks]')
  await page.selectOption('[name=level]','3')
  await page.selectOption('[name=time]','15-30')
  await page.locator('#more').click()
  await page.selectOption('[name=install]','true')
  await page.selectOption('[name=course]','python')
  await expect(page.locator('.item').first()).toBeVisible()
  const before=page.url()
  await page.locator('.item h3 a').first().click()
  await page.reload()
  await expect(page.locator('#task h3')).toBeVisible()
  await page.locator('.back').click()
  expect(page.url()).toBe(before)
  await expect(page.locator('[name=level]')).toHaveValue('3')
  expect(requests.filter(r=>r.includes('/vendor/python/'))).toEqual([])
})
test('Source files, copying, printing, zipped downloads and deep link',async({page,context})=>{
  await context.grantPermissions(['clipboard-read','clipboard-write'])
  const m=item('0117')
  await page.goto(url(m))
  await page.reload()
  await expect(page.locator('#task h3')).toHaveText(m.title)
  await expect(page.locator('details code')).toBeHidden()
  for(const [label,path] of [['Скачать задание',m.taskPath],['Скачать проект',m.downloadFiles[0]],['Скачать решение',m.solutionPaths[0]]]){
    if(label==='Скачать решение'){
      await page.locator('summary').click()
      await expect(page.locator('.hljs-keyword').first()).toBeVisible()
    }
    const [d]=await Promise.all([page.waitForEvent('download'),page.getByText(label).click()])
    expect(d.suggestedFilename()).toBe(path.split('/').pop())
    expect(readFileSync(await d.path()).equals(readFileSync('public-content/'+path))).toBe(true)
  }
  for(const [label,path] of [['Скопировать задание',m.taskPath],['Скопировать код',m.solutionPaths[0]]]){
    await page.getByText(label).click()
    await expect.poll(()=>page.evaluate(()=>navigator.clipboard.readText())).toBe(readFileSync('public-content/'+path,'utf8'))
  }
  await page.emulateMedia({media:'print'})
  await expect(page.locator('#solution')).toBeHidden()
  await expect(page.locator('#task')).toBeVisible()
})
test('Reduced motion and audio playback',async({page})=>{
  await page.emulateMedia({reducedMotion:'reduce'})
  await page.goto(url(item('0102')))
  await expect(page.locator('figure img')).toBeHidden()
  await page.locator('#animate').click()
  await expect.poll(()=>page.locator('figure img').evaluate(el=>el.naturalWidth)).toBeGreaterThan(0)
  await page.goto(url(item('0112')))
  const audio=page.locator('audio')
  await expect(audio).toHaveJSProperty('paused',true)
  await audio.evaluate(el=>el.play())
  await expect.poll(()=>audio.evaluate(el=>el.currentTime)).toBeGreaterThan(0)
})
test('Every card, Markdown file, solution and download',async({page})=>{
  test.setTimeout(240000)
  await page.goto('./#/catalog')
  await expect(page.locator('.item')).toHaveCount(items.length)
  const cards=await page.locator('.item').allTextContents()
  for(const [i,m] of items.entries()){
    const guide=guides[m.id]||m.guide
    for(const v of guide?[guide.title||m.title,guide.result]:[m.title,m.description,levels[m.difficulty],String(m.duration.minutes)])expect(cards[i]).toContain(v)
  }
  const bad=await page.evaluate(async list=>{
    const bad=[]
    const wait=async test=>{
      for(let i=0;i<300;i++){
        if(test())return
        await new Promise(r=>setTimeout(r,16))
      }
      throw Error('Timed out at '+location.hash)
    }
    for(const m of list){
      location.hash='/material/'+m.courseId+'/'+m.slug
      await wait(()=>document.querySelector('.detail h1')?.textContent===m.displayTitle)
      if(document.documentElement.scrollWidth>innerWidth)bad.push([m.id,'width'])
      if(m.demo.type==='standalone'){
        await wait(()=>document.querySelector('#task [data-file=task] p')&&document.querySelector('[data-file=how] p'))
        if(document.querySelector('#demo a[target=_blank]')?.getAttribute('href')!==m.demo.path)bad.push([m.id,'launch'])
        if(document.querySelector('#solution'))bad.push([m.id,'unexpected solution panel'])
        for(const path of new Set([m.demo.path,m.taskPath,...m.downloadFiles])){
          if(!document.querySelector('a[download][href="'+path+'"]'))bad.push([m.id,path])
        }
      }else if(m.taskPath){
        document.querySelector('#solution summary').click()
        await wait(()=>document.querySelector('#task h3')&&document.querySelector('code[data-file=code0]').textContent!=='Загрузка…'&&document.querySelector('[data-file=how] p'))
        if(document.querySelector('#task h3').textContent!==m.title)bad.push([m.id,'task'])
        if(document.querySelector('code[data-file=code0]').textContent!==(await (await fetch(m.solutionPaths[0])).text()))bad.push([m.id,'code'])
        for(const path of [m.taskPath,...m.solutionPaths,...m.downloadFiles]){
          if(!document.querySelector('a[download][href="'+path+'"]'))bad.push([m.id,path])
        }
      }else if(m.demo.launchMode==='on-page-guide'&&m.guide){
        if(!document.querySelector('.resource-guide h2')||document.querySelector('.resource-primary a'))bad.push([m.id,'on-page guide'])
        if(document.querySelector('.rights a[target=_blank]')?.getAttribute('href')!==m.source.url)bad.push([m.id,'guide reference'])
      }else if(document.querySelector('.block a[target=_blank]')?.getAttribute('href')!==m.demoUrl)bad.push([m.id,'link'])
      const img=document.querySelector('figure img')
      if(img)await img.decode()
    }
    return bad
  },items.map(m=>({...m,displayTitle:guides[m.id]?.title||m.title,
    demoUrl:guides[m.id]?.correctedSource||m.demo.url})))
  expect(bad).toEqual([])
})
for(const width of [1440,1280,768,390,320])test('Viewport '+width,async({page})=>{
  await page.setViewportSize({width,height:850})
  await page.goto('./')
  await expect(page.locator('.library-course').first()).toBeVisible()
  for(const route of ['/', '/course/python','/course/python/categories','/catalog','/material/python/fair-split','/material/python/f09-double-pendulum']){
    await page.goto('./#'+route)
    await expect(page.locator(route==='/catalog'?'.item':route==='/'?'.library-course':route.startsWith('/course')?'.entry':'.detail').first()).toBeVisible()
    if(route==='/material/python/fair-split'){
      await page.locator('summary').click()
      await expect(page.locator('code .hljs-keyword').first()).toBeVisible()
    }
    expect(await page.evaluate(()=>document.documentElement.scrollWidth),route).toBeLessThanOrEqual(width)
    if(route==='/')expect(await page.locator('.search button').evaluate(el=>el.clientHeight)).toBeLessThan(50)
  }
})

test('All task and project downloads match the checked-in originals',async({request})=>{
  test.setTimeout(180000)
  const paths=items.flatMap(m=>m.demo.type==='standalone'?[m.demo.path,m.taskPath,...m.downloadFiles]:m.taskPath?[m.taskPath,...m.solutionPaths,...m.downloadFiles]:[])
  for(const path of new Set(paths)){
    const response=await request.get(path)
    expect(response.status(),path).toBe(200)
    expect((await response.body()).equals(readFileSync('public-content/'+path)),path).toBe(true)
    await response.dispose()
  }
})

test('Markdown blocks arbitrary HTML and renders lists, code and tables',async({page})=>{
  const m=item('0021')
  await page.route('**/'+m.taskPath,route=>route.fulfill({body:[
    '# Example','','<img src=x onerror=alert(1)>','','[unsafe](javascript:alert(1))','','- first','- second','','| A | B |','|---|---|','| 1 | 2 |','','```python','print("ok")','```'
  ].join('\n')}))
  await page.goto(url(m))
  await expect(page.locator('#task table td')).toHaveCount(2)
  await expect(page.locator('#task li')).toHaveCount(2)
  await expect(page.locator('#task pre code')).toContainText('print')
  await expect(page.locator('#task img, #task .markdown a')).toHaveCount(0)
})

test('Catalog launch, cleanup on navigation and response integrity',async({page})=>{
  const m=item('0021')
  await page.goto('./#/catalog?run=1')
  await page.locator('.view').first().click()
  await expect(page.locator('#stop')).toBeVisible()
  await page.locator('.brand').click()
  await expect.poll(()=>page.workers().length).toBe(0)
  await page.route('**/'+m.demo.path,route=>route.fulfill({body:'# invalid hash'}))
  await page.goto(url(m))
  await page.locator('#start').click()
  await expect(page.locator('#status')).toContainText('Файл демонстрации изменился')
})

test('Web development shows all source lessons and links each one to its Drive folder',async({page})=>{
  const lessons=JSON.parse(readFileSync('public-content/data/lessons.json','utf8')).filter(l=>l.courseId==='web-development')
  expect(lessons).toHaveLength(40)
  await page.goto('./#/course/web-development')
  const entries=page.locator('.topics .entry')
  await expect(entries).toHaveCount(40)
  for(const [i,l] of lessons.entries()){
    await expect(entries.nth(i)).toContainText(l.title)
    await expect(entries.nth(i)).toHaveAttribute('href','#/course/web-development/lesson/'+l.id)
  }
  for(const l of [lessons[0],lessons[19],lessons.at(-1)]){
    await page.goto('./#/course/web-development/lesson/'+l.id)
    await expect(page.getByRole('heading',{name:l.title,level:1,exact:true})).toBeVisible()
    await expect(page.getByRole('link',{name:'Открыть папку',exact:true}))
      .toHaveAttribute('href','https://drive.google.com/drive/folders/'+sheet.folders['web-development'][l.displayNumber])
    const taskGroup=page.locator('[data-lesson-disclosure="group-tasks"]')
    const hasPractice=Array.from({length:8},(_,i)=>'web-0'+(i+1)).some(pack=>{
      try {
        return Boolean(JSON.parse(readFileSync('public-content/lesson-packs/'+pack+'.json','utf8')).lessons[l.id]?.tasks)
      } catch(error) {
        if(error.code==='ENOENT')return false
        throw error
      }
    })
    await expect(taskGroup).toHaveCount(hasPractice?1:0)
  }
})

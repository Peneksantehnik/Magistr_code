import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
const sheet=JSON.parse(readFileSync('src/sheet-config.json','utf8'))

test('First five web lessons keep the eight practical tasks, answers and downloads',async({page})=>{
  const rules=Array.from({length:5},(_,i)=>'Веб-разработка,'+(i+1)+',Задания,Практические задания,https://example.test/task,https://example.test/answer,')
  const csv=['Курс,Урок,Раздел,Название,Ссылка на материал,Ссылка на решение,Данные ресурса',...rules].join('\n')
  await page.route(sheet.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:csv}))
  for(let i=1;i<=5;i++){
    await page.goto('./#/course/web-development/lesson/web-development-lesson-'+i)
    await expect(page.getByRole('link',{name:'Открыть папку',exact:true})).toHaveAttribute('href','https://drive.google.com/drive/folders/'+sheet.folders['web-development'][i])
    await expect(page.getByText('В этом уроке пока нет материалов.',{exact:true})).toHaveCount(0)
    await expect(page.locator('.sheet-list')).toHaveCount(0)
    await expect(page.locator('.practice-group > summary')).toHaveText(['Задания','Доп. задания','Проекты'])
    await page.locator('[data-lesson-disclosure="group-tasks"] > summary').click()
    const practice=page.getByRole('region',{name:'Практические задания'})
    const cards=practice.locator('[data-lesson-disclosure^="card-tasks-"]')
    await expect(cards).toHaveCount(8)
    for(const card of await cards.all()){
      await card.locator('summary').first().click()
      await expect(card.getByText('Проверка:',{exact:true})).toBeVisible()
      await card.locator('.practice-answer summary').click()
      await expect(card.locator(i===3?'.practice-answer .markdown':'.practice-answer code.language-xml')).toBeVisible()
      if(i!==3)await expect(card.locator('.practice-answer html')).toHaveCount(0)
    }
    for(const name of ['Скачать все задания','Скачать решения',...(i===5?['Скачать учебные файлы']:[])]){
      const link=practice.getByRole('link',{name,exact:true})
      const rel=await link.getAttribute('href')
      const resource=await page.request.get(new URL(rel,page.url()).href)
      expect(resource.ok()).toBe(true)
      if(name==='Скачать все задания')expect(await resource.text()).toContain('## Практические задания')
      else expect((await resource.body()).subarray(0,2).toString()).toBe('PK')
    }
  }
})

test('Downloaded web solutions open locally, including offline navigation and pictures',async({page})=>{
  const {mkdtempSync, rmSync, readdirSync}=await import('node:fs')
  const {tmpdir}=await import('node:os')
  const {join}=await import('node:path')
  const {pathToFileURL}=await import('node:url')
  const {execFileSync}=await import('node:child_process')
  const dir=mkdtempSync(join(tmpdir(),'magistr-web-tests-'))
  const url=(...parts)=>pathToFileURL(join(dir,...parts)).href
  await page.context().route(/^https?:/,r=>r.abort())
  try{
    for(const i of [1,2,4,5]){
      const group=String(i)
      execFileSync('python3',['-m','zipfile','-e','public-content/lesson-packs/web-01/'+i+'/tasks-solutions.zip',join(dir,group)])
      for(let j=1;j<=8;j++){
        const folder=String(j).padStart(2,'0')
        for(const name of readdirSync(join(dir,group,folder)).filter(f=>f.endsWith('.html'))){
          await page.goto(url(group,folder,name))
          expect(await page.locator('body').innerText()).toBeDefined()
          expect(await page.locator('body').evaluate(body=>Boolean(body.innerText.trim()||body.querySelector('img')))).toBe(true)
          expect(await page.title()).not.toBe('')
          for(const image of await page.locator('img').all()){
            expect(await image.evaluate(el=>el.complete&&el.naturalWidth>0)).toBe(true)
          }
        }
      }
    }
    await page.goto(url('1','02','index.html'))
    await expect(page).toHaveTitle('Кино / 19:00')
    await expect(page.locator('body')).not.toContainText('Кино / 19:00')
    await page.goto(url('2','06','index.html'))
    await expect(page.getByText('Черновик: уточнить зал')).toBeHidden()
    await page.goto(url('4','07','index.html'))
    await expect(page.locator('ul')).toHaveCSS('list-style-type','square')
    await page.goto(url('5','02','index.html'))
    await page.getByRole('link',{name:'Смотреть экспонаты'}).click()
    await expect(page.getByRole('heading',{name:'Экспонаты'})).toBeVisible()
    await page.getByRole('link',{name:'Вернуться на главную'}).click()
    await expect(page.getByRole('heading',{name:'Музей звука'})).toBeVisible()
    await page.goto(url('5','06','index.html'))
    expect(await page.locator('img').evaluateAll(imgs=>imgs.map(img=>[img.width,img.height]))).toEqual([[80,80],[160,160]])
    await page.goto(url('5','08','index.html'))
    await page.keyboard.press('Tab')
    await expect(page.getByRole('link',{name:'Перейти к разделу Вход'})).toBeFocused()
    await page.keyboard.press('Enter')
    await expect(page).toHaveURL(/#entry$/)
  }finally{
    rmSync(dir,{recursive:true,force:true})
  }
})

test('Web extra exercises and projects use the same expandable cards as Python',async({page})=>{
  const packs=JSON.parse(readFileSync('public-content/lesson-packs/web-01.json','utf8')).lessons
  const lines=['Курс,Урок,Раздел,Название,Ссылка на материал,Ссылка на решение,Данные ресурса']
  for(const [key,pack] of Object.entries(packs)){
    const lesson=key.split('-').at(-1)
    for(const [section,title] of [['Доп. задания','Дополнительные задания'],['Проекты',pack.projects[0].title]]){
      lines.push(['Веб-разработка',lesson,section,title,'https://example.test/task','https://example.test/answer',''].map(s=>'"'+s.replaceAll('"','""')+'"').join(','))
    }
  }
  await page.route(sheet.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:lines.join('\n')}))
  const names={
    extra:{section:'Доп. задания',region:'Дополнительные задания',downloads:['Скачать все задания','Скачать решения']},
    projects:{section:'Проекты',region:'Мини-проекты',downloads:['Скачать задание','Скачать проект']}
  }
  async function checkPack(type,num,cards,reference=false){
    const group=page.locator('[data-lesson-disclosure="group-'+type+'"]')
    await expect(group.locator(':scope > summary')).toHaveText(names[type].section)
    await expect(group).not.toHaveAttribute('open','')
    await group.locator(':scope > summary').click()
    const pack=group.getByRole('region',{name:names[type].region})
    const boxes=pack.locator('.practice-card')
    if(!reference)await expect(boxes).toHaveCount(cards)
    const box=boxes.first()
    await box.locator(':scope > summary').click()
    const answer=box.locator('.practice-answer')
    await expect(answer).not.toHaveAttribute('open','')
    await answer.getByText('Показать решение',{exact:true}).click()
    await expect(answer.locator(num===3?'.markdown':'pre code')).toBeVisible()
    if(!reference){
      const downloads=type==='projects'&&[2,4].includes(num)
        ?['Скачать условие','Скачать полный комплект (.zip)']:names[type].downloads
      for(const name of downloads){
        const link=pack.getByRole('link',{name,exact:true})
        const r=await page.request.get(new URL(await link.getAttribute('href'),page.url()).href)
        expect(r.ok()).toBe(true)
        if(name==='Скачать решения'||name==='Скачать проект'||name==='Скачать полный комплект (.zip)')expect((await r.body()).subarray(0,2).toString()).toBe('PK')
        else expect(await r.text()).toContain('# ')
      }
      await expect(group.locator('.sheet-list')).toHaveCount(0)
    }
  }
  await page.goto('./#/course/python/lesson/python-lesson-1')
  await checkPack('extra',1,0,true)
  await checkPack('projects',1,0,true)
  for(let i=1;i<=5;i++){
    await page.goto('./#/course/web-development/lesson/web-development-lesson-'+i)
    await checkPack('extra',i,4)
    await checkPack('projects',i,1)
  }
})

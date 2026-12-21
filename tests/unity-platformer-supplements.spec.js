import {test, expect} from '@playwright/test'
import {mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {pathToFileURL} from 'node:url'
import supplements from '../src/unity-platformer-supplements.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

const scenarios = {
  21:{heading:'Переход через провал', tests:[
    [['left'],/^Run .* на земле/],[['drift'],/^Idle .* на земле/],
    [['run','jump','jump'],/^Jump .* в воздухе .* входов в Jump 1/],
    [['tick','tick'],/^Run .* посадка/],
    [['reset','run','jump','tick','release','tick'],/^Idle .* посадка/],
    [['reset','edge'],/^Jump .* в воздухе/],
  ]},
  22:{heading:'Эстафета жетонов', tests:[
    [['box'],/^Очки 0 .* возвратов 0/],
    [['double','first'],/^Очки 2 .* жетонов 1\/3/],
    [['fall'],/^Очки 2 .* возвратов 1/],
    [['second'],/^Очки 4/],[['third'],/^Очки 6 .* жетонов 3\/3/],
  ]},
  23:{heading:'Дежурные роботы', tests:[
    [['c'],/^Время 3 с .* первая 6\/6 движение .* вторая 3\/4 движение/],
    [['b'],/^Время 4 с .* первая 4\/6 движение .* вторая 4\/4 пауза/],
    [['b','b'],/^Время 6 с .* первая 0\/6 движение .* вторая 2,5\/4 движение/],
    [['c'],/^Время 9 с .* первая 6\/6 движение .* вторая 0\/4 движение/],
  ]},
  24:{heading:'Цветные плитки',cardTitle:'Испытание цветных мишеней', tests:[
    [['hold'],/^Очки 1 .* плитки A/],[['yellow'],/^Очки 1/],
    [['tick','yellow'],/^Очки 2 .* плитки B/],
    [['pause','blue'],/^Очки 2 .* пауза/],[['pause','tick','blue'],/^Очки 3 .* плитки A/],
    [['finish','tick','yellow'],/^Очки 3 .* закончено/],
  ]},
}

for (const [id, files] of Object.entries(supplements)) {
  const number=Number(files.source.match(/unity-lesson-(\d{2})-editable-source\.zip$/)[1])
  const s=scenarios[number]
  test('Unity '+number+' platformer learner route, actual downloads and exact offline model',async({page,browser})=>{
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.setViewportSize({width:390,height:844})
    await page.goto('./#/course/unity-development/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    const card=group.locator('.practice-card').filter({has:page.getByText(s.cardTitle??s.heading,{exact:true})})
    await card.locator(':scope > summary').click()
    await expect(card.getByText(/Готовой сцены Unity нет/)).toBeVisible()
    await expect(card.getByText(/импорт и запуск в Unity Editor не проверены/)).toBeVisible()
    if(number===24)await expect(card.getByText(/Отдельный мирный допматериал: цветные плитки/)).toBeVisible()
    const download=async(label,name)=>{
      const link=card.getByRole('link',{name:label,exact:true})
      await expect(link).toHaveAttribute('href',name)
      const [result]=await Promise.all([page.waitForEvent('download'),link.click()])
      const local=await result.path()
      expect(result.suggestedFilename()).toBe(name.split('/').at(-1))
      expect(readFileSync(local)).toEqual(readFileSync('public-content/'+name))
      return local
    }
    const source=await download('Скачать исходники C# и тренажёр (.zip)',files.source)
    const code=await download('Скачать отдельный файл с правилами (.cs)',files.code)
    await download('Скачать условие',files.condition)
    const original=await download('Скачать исходное описание (.zip)',files.original)
    execFileSync('unzip',['-t',source])
    expect(execFileSync('unzip',['-p',source,'README.md'])).toEqual(execFileSync('unzip',['-p',original,'README.md']))
    expect(execFileSync('unzip',['-p',source,'solution/Assets/MagistrOrbit/L'+number+'/'+files.code.split('/').at(-1)])).toEqual(readFileSync(code))
    const offline=execFileSync('unzip',['-p',source,'solution/browser-lab.html'])
    expect(offline).toEqual(readFileSync('public-content/'+files.lab))

    const view=card.getByRole('link',{name:'Открыть браузерный тренажёр',exact:true})
    await expect(view).toHaveAttribute('href',files.lab)
    const [popup]=await Promise.all([page.waitForEvent('popup'),view.click()])
    await expect(popup.getByRole('heading',{level:1})).toHaveText(s.heading)
    await expect(popup.getByText(/не заменяет проверку в Unity Editor/i)).toBeVisible()
    await popup.close()

    const temp=mkdtempSync(join(tmpdir(),'unity-platformer-lab-'))
    const lab=join(temp,'browser-lab.html')
    writeFileSync(lab,offline)
    try{
      for (const width of [360,960]) {
        const context=await browser.newContext({offline:true,viewport:{width,height:760}})
        try{
          const isolated=await context.newPage()
          const errors=[]
          isolated.on('pageerror',e=>errors.push(String(e)))
          isolated.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())})
          await isolated.goto(pathToFileURL(lab).href)
          for(const [steps,state] of s.tests){
            for(const step of steps)await isolated.locator('#'+step).press('Enter')
            await expect(isolated.locator('#stats')).toHaveText(state)
          }
          expect(errors).toEqual([])
          expect(await isolated.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
        }finally{await context.close()}
      }
    }finally{rmSync(temp,{recursive:true,force:true})}
  })
}

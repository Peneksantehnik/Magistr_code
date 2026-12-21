import {test, expect} from '@playwright/test'
import {mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {pathToFileURL} from 'node:url'
import supplements from '../src/unity-project-supplements.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

const scenarios = {
  13:{heading:'Табло орбитального стенда', tests:[
    [[],/Очки 0 .* жизни 3 .* рекорд 0/],
    [['a','b','b'],/Очки 35 .* рекорд 35/],
    [['reset','a'],/Очки 10 .* рекорд 35/],
  ]},
  14:{heading:'Орбитальный маршрут', tests:[
    [['a'],/кометы 1 .* маяки 0/],
    [['b','b'],/маяки 1 .* маяки со следом 1/],
    [['takeBeacon','takeBeacon','takeComet'],/очки 35/],
    [['reset','a','b','c'],/кометы 0 .* маяки 0/],
  ]},
  15:{heading:'Два экрана и пауза', tests:[
    [['play','point','pause'],/^Пауза .* ×0 .* 10/],
    [['pause'],/^Игра .* ×1 .* 10/],
    [['pause','restart'],/^Игра .* ×1 .* 0/],
    [['menu','play','finish','Escape'],/^Конец игры .* ×0/],
    [['restart'],/^Игра .* ×1 .* 0/],
  ]},
  16:{heading:'Мастерская модулей', tests:[
    [['pulse','a','double','pulse'],/лампы 1 .* усиление да/],
    [['b','pulse'],/лампы 2/],
    [['c','double','d','shield','touch'],/усиление да .* щит нет .* жизни 3/],
    [['touch','c','pulse'],/лампы 1 .* усиление нет .* жизни 2/],
    [['end','double','pulse'],/лампы 0 .* усиление нет/],
  ]},
  17:{heading:'Лист рассадки', target:'#result', tests:[
    [[],/^R1-S1\s+R1-S2\s+R1-S3\s+R2-S1\s+R2-S2\s+R2-S3\s+Итого: 6$/],
    [['min'],/^R1-S1\s+Итого: 1$/],[['max'],/R4-S5\s+Итого: 20$/],
  ]},
  18:{heading:'Прыжковый стенд «Мостик»', tests:[
    [['right','right','right'],/^X 0 .* на земле/],
    [['right','right','jump','right','jump'],/^X 3 .* в воздухе/],
    [['right'],/^X 4 .* туда пройдено/],
    [['right','right','right','right'],/^X 7 .* туда пройдено/],
    [['left','left','left','jump','left','left'],/^X 2 .* лицом влево .* туда и обратно/],
  ]},
  19:{heading:'Карта «Две террасы»', tests:[
    [[],/^X 0 .* земля 28 .* декор 4 .* яма открыта/],
    [['layer','step','step','step','step','step'],/^X 4 .* земля 28 .* декор 0 .* яма открыта/],
    [['overlay'],/^X 4 .* яма перекрыта/],
    [['overlay','jump'],/^X 6 .* яма открыта/],
    [['step','step','step','step'],/^X 10/],
  ]},
  20:{heading:'Уголок живой станции', tests:[
    [['move','move','move','move','move'],/^Герой 5 .* камера 5 .* обзор 4 .* Idle 2 .* фонарь 2 .* герой в кадре/],
    [['zoom','lantern','time'],/^Герой 5 .* камера 5 .* обзор 6 .* Idle 1 .* фонарь 2/],
    [['restart','camera','move','move','move','move','move'],/^Герой 5 .* камера 0 .* герой вне кадра/],
  ]},
}

for (const [id, files] of Object.entries(supplements)) {
  const number=Number(files.source.match(/unity-lesson-(\d{2})-editable-source\.zip$/)[1])
  const s=scenarios[number]
  test('Unity '+number+' actual learner project downloads and offline browser model',async({page,browser})=>{
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.setViewportSize({width:390,height:844})
    await page.goto('./#/course/unity-development/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    const card=group.locator('.practice-card').filter({has:page.getByText(s.heading,{exact:true})})
    await card.locator(':scope > summary').click()
    if(number===17){
      await expect(card.getByText(/Консольный проект C#: нужен .NET 8 SDK, Unity не нужна/)).toBeVisible()
      await expect(card.getByText('dotnet run --project SeatPlan.csproj -- 2 3',{exact:true})).toBeVisible()
      await expect(card.getByText(/Готовой сцены Unity нет/)).toHaveCount(0)
    }else{
      await expect(card.getByText(/Готовой сцены Unity нет/)).toBeVisible()
      await expect(card.getByText(/импорт и запуск в Unity Editor не проверены/)).toBeVisible()
    }
    const download=async(label,name)=>{
      const link=card.getByRole('link',{name:label,exact:true})
      await expect(link).toHaveAttribute('href',name)
      const [result]=await Promise.all([page.waitForEvent('download'),link.click()])
      const local=await result.path()
      expect(result.suggestedFilename()).toBe(name.split('/').at(-1))
      expect(readFileSync(local)).toEqual(readFileSync('public-content/'+name))
      return local
    }
    const source=await download(number===17?'Скачать проект для .NET 8 и тренажёр (.zip)':'Скачать исходники C# и тренажёр (.zip)',files.source)
    await download('Скачать условие',files.condition)
    const original=await download('Скачать исходное описание (.zip)',files.original)
    execFileSync('unzip',['-t',source])
    expect(execFileSync('unzip',['-p',source,'README.md'])).toEqual(execFileSync('unzip',['-p',original,'README.md']))
    const offline=execFileSync('unzip',['-p',source,'solution/browser-lab.html'])
    expect(offline).toEqual(readFileSync('public-content/'+files.lab))

    const view=card.getByRole('link',{name:'Открыть браузерный тренажёр',exact:true})
    await expect(view).toHaveAttribute('href',files.lab)
    const [popup]=await Promise.all([page.waitForEvent('popup'),view.click()])
    await expect(popup.getByRole('heading',{level:1})).toHaveText(s.heading)
    await expect(popup.getByText(/не заменяет (?:C# и )?проверку в Unity Editor/i)).toBeVisible()
    await popup.close()

    const temp=mkdtempSync(join(tmpdir(),'unity-project-lab-'))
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
            for(const step of steps){
              if(step==='Escape')await isolated.keyboard.press('Escape')
              else await isolated.locator('#'+step).press('Enter')
            }
            await expect(isolated.locator(s.target??'#stats')).toHaveText(state)
          }
          expect(errors).toEqual([])
          expect(await isolated.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
        }finally{await context.close()}
      }
    }finally{rmSync(temp,{recursive:true,force:true})}
  })
}

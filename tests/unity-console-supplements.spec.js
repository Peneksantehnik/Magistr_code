import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
import packs from '../src/unity-console-supplements.json' with {type:'json'}
for(const [id,files] of Object.entries(packs)){
 const n=Number(files.source.match(/lesson-(\d+)-console/)[1])
 test('Unity OOP '+n+' working standalone C# package and offline model',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.goto('./#/course/unity-development/lesson/'+id)
  const group=page.locator('[data-lesson-disclosure=group-projects]')
  await group.locator(':scope > summary').click()
  const card=group.locator('[data-lesson-disclosure^=card-projects-]').first()
  await card.locator(':scope > summary').click()
  await expect(card.getByText('dotnet run --project Practice.csproj',{exact:true})).toBeVisible()
  await expect(card.getByText(/не выполняет C#/)).toBeVisible()
  const download=async(label,path)=>{
    const l=card.getByRole('link',{name:label,exact:true})
    await expect(l).toHaveAttribute('href',path)
    const [d]=await Promise.all([page.waitForEvent('download'),l.click()])
    const file=await d.path()
    expect(readFileSync(file)).toEqual(readFileSync('public-content/'+path))
    return file
  }
  const archive=await download('Скачать готовый проект .NET 8 и тренажёр (.zip)',files.source)
  const old=await download('Скачать прежний пример C# (.zip)',files.original)
  const code=await download('Скачать отдельный исходник C# (.cs)',files.editable)
  const name=files.editable.split('/').at(-1)
  expect(execFileSync('unzip',['-p',archive,'solution/'+name])).toEqual(readFileSync(code))
  expect(execFileSync('unzip',['-p',old,'solution/'+name])).toEqual(readFileSync(code))
  expect(execFileSync('unzip',['-p',archive,'README.md'])).toEqual(execFileSync('unzip',['-p',old,'README.md']))
  expect(execFileSync('unzip',['-p',archive,'solution/browser-lab.html'])).toEqual(readFileSync('public-content/'+files.lab))
  expect(execFileSync('unzip',['-p',archive,'solution/Practice.csproj'],{encoding:'utf8'})).toContain('<TargetFramework>net8.0</TargetFramework>')
  const link=card.getByRole('link',{name:'Открыть браузерный тренажёр',exact:true});await expect(link).toHaveAttribute('href',files.lab)
  const [pop]=await Promise.all([page.waitForEvent('popup'),link.click()])
  await expect(pop.getByText(/не выполнение C#/)).toBeVisible()
  const click=name=>pop.getByRole('button',{name,exact:true}).click()
  const out=pop.locator('#out')
  if(n===52){
    await expect(out).toHaveText('Старт · остаток 2/4')
    await click('Использовать утренний');await click('Использовать утренний');await click('Использовать утренний')
    await expect(out).toHaveText('Отказ: визитов нет · остаток 0/4')
    await click('Использовать вечерний');await expect(out).toHaveText('Визит принят · остаток 0/3')
    await click('Сначала');await expect(out).toHaveText('Старт · остаток 2/4')
    await click('Повторить сценарий C#');await expect(out).toHaveText('Сценарий Main · остаток 0/3')
  }else if(n===53){
    await click('Стойка');await expect(out).toContainText('Exhibit · Label: Стойка · Только общие свойства')
    await click('Лес');await expect(out).toContainText('PhotoExhibit · Label: Лес · ImageKey: pine')
    await click('Письмо');await expect(out).toContainText('TextExhibit · Label: Письмо · Caption: Привет')
    await click('Показать общие Label');await expect(out).toHaveText('Label: Стойка / Лес / Письмо')
  }else if(n===54){
    await click('Вызвать Show для всех');await expect(out).toHaveText('Сообщения: Утро / Ночь / Дождь')
    await click('Добавить Туман');await click('Добавить Туман');await expect(out).toHaveText('Типов в списке: 4')
    await click('Вызвать Show для всех');await expect(out).toHaveText('Сообщения: Утро / Ночь / Дождь / Туман')
    await click('Сначала');await expect(out).toHaveText('Старт: 3 типа')
  }else {
    await expect(out).toHaveText('Старт · энергия 98')
    await click('Зарядить');await expect(out).toHaveText('Заряд принят · энергия 100')
    await pop.getByLabel('Количество энергии').fill('100');await click('Потратить');await expect(out).toHaveText('Расход принят · энергия 0')
    await pop.getByLabel('Количество энергии').fill('1');await click('Потратить');await expect(out).toHaveText('Отказ: недопустимый расход · энергия 0')
    await pop.getByLabel('Количество энергии').fill('-1');await click('Зарядить');await expect(out).toHaveText('Отказ: заряд должен быть положительным · энергия 0')
    await pop.getByLabel('Количество энергии').fill('');await click('Зарядить');await expect(out).toContainText('Введите целое число')
    await click('Повторить сценарий C#');await expect(out).toContainText('100 → 0 → False')
    await click('Сначала');await expect(out).toHaveText('Старт · энергия 98')
  }
  await pop.setViewportSize({width:390,height:844})
  expect(await pop.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth)).toBeLessThanOrEqual(1)
  await pop.close()
 })
}
for(const [id,files] of Object.entries(packs)){
 const n=Number(files.source.match(/lesson-(\d+)-console/)[1])
 test('Unity OOP '+n+' extracted model works without network',async({browser},testInfo)=>{
  const folder=testInfo.outputPath('extracted')
  execFileSync('unzip',['-q','public-content/'+files.source,'-d',folder])
  const context=await browser.newContext({offline:true,viewport:{width:360,height:800}})
  const page=await context.newPage()
  const errors=[];const network=[]
  page.on('pageerror',e=>errors.push(String(e)))
  page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())})
  await page.goto('file://'+folder+'/solution/browser-lab.html')
  const actions={52:'Повторить сценарий C#',53:'Показать общие Label',54:'Вызвать Show для всех',55:'Повторить сценарий C#'}
  if(n===54)await page.getByRole('button',{name:'Добавить Туман'}).click()
  await page.getByRole('button',{name:actions[n],exact:true}).click()
  const output={52:'0/3',53:'Стойка / Лес / Письмо',54:'Утро / Ночь / Дождь / Туман',55:'100 → 0 → False'}
  await expect(page.locator('#out')).toContainText(output[n])
  expect(errors).toEqual([]);expect(network).toEqual([])
  expect(await page.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth)).toBeLessThanOrEqual(1)
  await context.close()
 })
}

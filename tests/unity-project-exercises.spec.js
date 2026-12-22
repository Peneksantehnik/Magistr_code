import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const rows=[
 [48,'unity-development-drive-1JtD040y8cDa6MfYURW3Isf8oTOTQlQX2','10'],
 [49,'unity-development-drive-1msAtSQacQ3DKHC1ws98cDxrjLYNcG180','10'],
 [50,'unity-development-drive-15NmhPC64qwynmPCc1mVFV9V2rYL8L4B2','10'],
 [51,'unity-development-drive-1P04zb35gxA12O8DtSb-4hZp3YIpeeHMO','11'],
]
for(const [n,id,block] of rows){
 test('Unity project exercises match working browser model '+n,async({page})=>{
  const pack=JSON.parse(readFileSync('public-content/lesson-packs/unity-'+block+'.json','utf8')).lessons[id]
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.goto('./#/course/unity-development/lesson/'+id)
  for(const key of ['tasks','extra']){
    const group=page.locator('[data-lesson-disclosure="group-'+key+'"]')
    if(await group.getAttribute('open')===null)await group.locator(':scope > summary').click()
    const expected=pack[key],cards=group.locator('[data-lesson-disclosure^=card-'+key+'-]')
    await expect(cards).toHaveCount(expected.exercises.length)
    for(const [i,item] of expected.exercises.entries()){
      const card=cards.nth(i)
      await expect(card.locator(':scope > summary')).toContainText(item.title)
      await card.locator(':scope > summary').click()
      await expect(card.locator('.practice-content').first()).toContainText('Как проверить:')
      await card.locator('.practice-answer > summary').click()
      await expect(card.locator('.practice-answer .markdown')).toContainText(item.solution)
    }
    const [download]=await Promise.all([page.waitForEvent('download'),group.getByRole('link',{name:'Скачать решения',exact:true}).click()])
    const file=await download.path()
    expect(readFileSync(file)).toEqual(readFileSync('public-content/'+expected.solutionPath))
    for(const [i,item] of expected.exercises.entries()){
      expect(execFileSync('unzip',['-p',file,String(i+1).padStart(2,'0')+'-Решение.md'],{encoding:'utf8'})).toContain(item.solution)
    }
    const [conditions]=await Promise.all([page.waitForEvent('download'),group.getByRole('link',{name:'Скачать все задания',exact:true}).click()])
    expect(readFileSync(await conditions.path())).toEqual(readFileSync('public-content/'+expected.taskPath))
  }
  const projects=page.locator('[data-lesson-disclosure=group-projects]')
  await projects.locator(':scope > summary').click()
  const card=projects.locator('[data-lesson-disclosure^=card-projects-]').first()
  await card.locator(':scope > summary').click()
  const link=card.getByRole('link',{name:'Открыть браузерный тренажёр',exact:true})
  const [pop]=await Promise.all([page.waitForEvent('popup'),link.click()])
  const click=label=>pop.getByRole('button',{name:label,exact:true}).click()
  const out=pop.locator('#out')
  if(n===48){
    await click('Пройти к выходу');await expect(out).toHaveText('Архив закрыт · 0/3')
    await click('Жетон B');await expect(out).toHaveText('Жетон B добавлен · 1/3')
    await click('Жетон B');await expect(out).toHaveText('Повтор: счёт не изменился · 1/3')
    await click('Жетон A');await click('Пройти к выходу');await expect(out).toHaveText('Архив закрыт · 2/3')
    await click('Жетон C');await click('Пройти к выходу');await expect(out).toHaveText('Архив открыт · 3/3')
    await click('Новый заход');await click('Пройти к выходу');await expect(out).toHaveText('Архив закрыт · 0/3')
    await click('Жетон C');await click('Жетон A');await click('Жетон B');await click('Пройти к выходу');await expect(out).toHaveText('Архив открыт · 3/3')
  }else if(n===49){
    await click('Открыть конверт');await expect(out).toHaveText('Открыт · вложение видно')
    const open=await pop.locator('#sample svg').innerHTML()
    await click('Закрыть конверт');await expect(out).toHaveText('Закрыт · виден клапан')
    expect(await pop.locator('#sample svg').innerHTML()).not.toBe(open)
    for(const name of ['envelope-closed.svg','envelope-open.svg','seal.svg','cloud.svg'])await expect(pop.getByText(name,{exact:true})).toBeVisible()
  }else if(n===50){
    await click('Силуэт');await expect(out).toContainText('Основание, Стойка, Крыша')
    await click('Размеры');await expect(out).toContainText('2.4 × 1.6 м; высота всей модели 2.3 м')
    await click('Опора');await expect(out).toContainText('Низ основания на Z=0')
  }else {
    await click('T=0');await expect(out).toHaveText('T=0 · RGB 32, 64, 96 · Покой')
    await click('T=0,5');await expect(out).toHaveText('T=0,5 · RGB 128, 112, 80 · Смешано')
    await click('T=1');await expect(out).toHaveText('T=1 · RGB 224, 160, 64 · Сигнал')
    await click('T=0');await expect(out).toHaveText('T=0 · RGB 32, 64, 96 · Покой')
  }
  await pop.setViewportSize({width:390,height:844})
  expect(await pop.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth)).toBeLessThanOrEqual(1)
  await pop.close()
 })
}

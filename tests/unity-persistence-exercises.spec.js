import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const rows=[
 [56,'unity-development-drive-1hdBLxxao7VDmJA_OTqxQenerlK2uD_G-','12'],
 [57,'unity-development-drive-1Rppp0dZB_sqG7uQvjTlAnasEFAJmZEJD','12'],
]
for(const [n,id,block] of rows){
 test('Unity persistence and profiling exercises match model '+n,async({page})=>{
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
  if(n===56){
    await click('Чистый старт');await expect(out).toContainText('Файла нет, значения по умолчанию · 50% · подсказки вкл')
    await pop.locator('#vol').fill('37');await pop.locator('#tips').uncheck();await click('Записать в модель')
    await expect(pop.locator('#file')).toHaveValue('{"volume":37,"tips":false}')
    await pop.locator('#vol').fill('90');await pop.locator('#tips').check()
    await click('Загрузить из модели');await expect(out).toHaveText('Прочитано · 37% · подсказки выкл')
    await click('Чистый старт');await expect(pop.locator('#file')).toHaveValue('');await expect(out).toContainText('50% · подсказки вкл')
    await click('Повреждение');await expect(out).toContainText('Повреждение, значения по умолчанию')
    for(const text of ['{"volume":101,"tips":true}','{"volume":42,"tips":"yes"}']){
      await pop.locator('#file').fill(text);await click('Загрузить из модели');await expect(out).toContainText('Повреждение, значения по умолчанию · 50%')
    }
    await pop.locator('#vol').fill('100');await click('Записать в модель');await expect(out).toHaveText('Запись в модель: 100%')
    for(const invalid of ['101','']){
      await pop.locator('#vol').fill(invalid);await click('Записать в модель');await expect(out).toContainText('Громкость должна быть целым')
      await expect(pop.locator('#file')).toHaveValue('{"volume":100,"tips":true}')
    }
  }else{
    await click('Сравнить');await expect(out).toHaveText('Сначала сними данные исходной точки и копии')
    await click('Контрольная точка');await expect(out).toHaveText('Исходное: 120 частиц, 17/18/19 мс, среднее 18 мс')
    await click('Отдельная копия');await expect(out).toHaveText('Копия: 80 частиц, 14/15/16 мс, среднее 15 мс')
    await click('Сравнить');await expect(out).toHaveText('Среднее 18 → 15 мс (−3 мс); изменено только число частиц')
    await click('Вернуться к исходному');await expect(out).toContainText('Возврат: исходные 120 частиц')
    await click('Сравнить');await expect(out).toHaveText('Сначала сними данные исходной точки и копии')
  }
  await pop.setViewportSize({width:390,height:844})
  expect(await pop.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth)).toBeLessThanOrEqual(1)
  await pop.close()
 })
}

import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const rows=[
 [44,'unity-development-drive-1OSTBepCgaCuUFD6qumoxNccWdK6_Es55','09'],
 [45,'unity-development-drive-1m8UTC_gbpJLUpqYwW5DmP6B4AEZdZDZ8','09'],
 [46,'unity-development-drive-14dO9SFGGQ-KNuqI72PnIigGjHk5lcLbw','10'],
 [47,'unity-development-drive-1ARX1QQpkJ_AtFvhdXjvNHjN0ZKiCf0iv','10'],
]
for(const [n,id,block] of rows){
 test('Unity crystal exercises match working browser model '+n,async({page})=>{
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
  if(n===44){
    await expect(out).toHaveText('пусто / пусто · 0/2 · выход закрыт')
    await click('Левое гнездо');await expect(out).toHaveText('синий / пусто · 1/2 · выход закрыт')
    await click('Левое гнездо');await click('Правое гнездо');await expect(out).toHaveText('янтарный / синий · 0/2 · выход закрыт')
    await click('Левое гнездо');await click('Левое гнездо');await expect(out).toHaveText('синий / синий · 1/2 · выход закрыт')
    await click('Правое гнездо');await expect(out).toHaveText('синий / янтарный · 2/2 · выход открыт')
    await click('Правое гнездо');await expect(out).toHaveText('синий / пусто · 1/2 · выход закрыт')
    await click('Сначала');await click('Сначала');await expect(out).toHaveText('пусто / пусто · 0/2 · выход закрыт')
  }else if(n===45){
    await click('Треугольник в ★');await expect(out).toContainText('для ★ нужна звезда · 0/2')
    const star=pop.getByRole('button',{name:'Звезда в ★',exact:true})
    await star.press('Enter');await expect(out).toContainText('★ На месте · 1/2')
    await star.press('Enter');await expect(out).toContainText('1/2')
    await pop.getByRole('button',{name:'Треугольник в ▲',exact:true}).press('Space');await expect(out).toContainText('2/2 · ✓ Выход открыт')
    await click('Сначала');await click('Треугольник в ▲');await click('Треугольник в ★');await expect(out).toContainText('1/2 · Выход закрыт')
    await click('Звезда в ★');await expect(out).toContainText('2/2 · ✓ Выход открыт')
  }else if(n===46){
    await click('Очистить журнал');await expect(out).toHaveText('Журнал пуст')
    await click('Чистая пара');await expect(out).toHaveText('Чистая пара: 2/2, выход открыт')
    await click('Неверная пара');await expect(out).toContainText('Неверная пара: 0/2, выход закрыт')
    await click('Потерять предмет');await expect(out).toContainText('Предмет потерян: 1/2')
    await click('Вернуть предмет');await expect(out).toContainText('Предмет возвращён: 2/2, выход открыт')
    await click('Вернуть предмет');await expect(out).toContainText('Нечего возвращать')
    await click('Потерять предмет');await click('Очистить журнал');await click('Вернуть предмет');await expect(out).toHaveText('Нечего возвращать')
  }else {
    await click('Цель / 0 из 2');await expect(out).toContainText('Цель (15 с)')
    await click('Решение / 2 из 2');await expect(out).toContainText('Решение (30 с)')
    await click('Проверка и ограничение');await expect(out).toContainText('Проверка (15 с)')
    await expect(out).toContainText('браузер не проверяет физику Unity')
  }
  await pop.setViewportSize({width:390,height:844})
  expect(await pop.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth)).toBeLessThanOrEqual(1)
  await pop.close()
 })
}

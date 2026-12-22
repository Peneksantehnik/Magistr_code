import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const pack=JSON.parse(readFileSync('public-content/lesson-packs/game-03.json','utf8')).lessons
const rows=[
 ['game-development-drive-1jTUjBRqO9lJq40bUrjU15LTVdKMfmoOi','13',[
  ['tasks',4,'Бриф 1 при Финиш 0','Финиш проверяется Шлемом по касанию'],
  ['extra',0,'Два раза подряд введи 5','Бриф принят = 0']]],
 ['game-development-drive-1ADwaAVVrMb16gJtDOqhiCMBkEHPiRR_O','14',[
  ['tasks',3,'В обоих случаях Финиш = 0','обе переменные равны 1'],
  ['tasks',4,'после контакта «Финал»','установи Финиш = 1'],
  ['extra',3,'Счётчик 1','Финиш = 0']]],
 ['game-development-drive-1WBkM-GCZXpGhWINby2icqIQ8pABkY-B4','15',[
  ['tasks',3,'после 1 и Турникет открыт = 1','Турникет открыт = 0'],
  ['tasks',4,'Билеты остаются 1','не позволяет списывать билет второй раз'],
  ['tasks',5,'X не меняет состояние','x > 125 И Турникет открыт = 1'],
  ['extra',1,'Билет не становится отрицательным','Билеты < Цена']]],
]
for (const [id,number,guards] of rows){
 test('Scratch independent project exercises and gate-consistent answers in lesson '+number,async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.goto('./#/course/game-development/lesson/'+id)
  for(const key of ['tasks','extra']){
    const group=page.locator('[data-lesson-disclosure="group-'+key+'"]')
    if(await group.getAttribute('open')===null)await group.locator(':scope > summary').click()
    const expected=pack[id][key]
    const cards=group.locator('[data-lesson-disclosure^=card-'+key+'-]')
    await expect(cards).toHaveCount(expected.exercises.length)
    for(const [i,item] of expected.exercises.entries()){
      const card=cards.nth(i)
      await expect(card.locator(':scope > summary')).toContainText(item.title)
      await card.locator(':scope > summary').click()
      await expect(card.locator('.practice-content').first()).toContainText('Как проверить:')
      await card.locator('.practice-answer > summary').click()
      await expect(card.locator('.practice-answer .markdown')).toContainText(item.solution)
      for(const [g,j,prompt,answer] of guards.filter(x=>x[0]===key&&x[1]===i)){
        await expect(card.locator('.practice-content').first()).toContainText(prompt)
        await expect(card.locator('.practice-answer .markdown')).toContainText(answer)
      }
    }
    const [download]=await Promise.all([page.waitForEvent('download'),group.getByRole('link',{name:'Скачать решения',exact:true}).click()])
    const file=await download.path()
    expect(readFileSync(file)).toEqual(readFileSync('public-content/'+expected.solutionPath))
    for(const [i,item] of expected.exercises.entries()){
      const name=String(i+1).padStart(2,'0')+'-Решение.md'
      expect(execFileSync('unzip',['-p',file,name],{encoding:'utf8'})).toContain(item.solution)
    }
    const [conditions]=await Promise.all([page.waitForEvent('download'),group.getByRole('link',{name:'Скачать все задания',exact:true}).click()])
    expect(readFileSync(await conditions.path())).toEqual(readFileSync('public-content/'+expected.taskPath))
  }
 })
}

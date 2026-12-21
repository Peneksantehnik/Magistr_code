import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const rows = [
  ['game-development-drive-1ADwaAVVrMb16gJtDOqhiCMBkEHPiRR_O', '14', 'с одной меткой остаётся «Начало», с двумя'],
  ['game-development-drive-1WBkM-GCZXpGhWINby2icqIQ8pABkY-B4', '15', 'повторное касание не тратит второй билет'],
]
for (const [id, number, guard] of rows) {
  test('Scratch task 7 respects the finish gate in lesson '+number, async ({page}) => {
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.goto('./#/course/game-development/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure="group-tasks"]')
    if(await group.getAttribute('open')===null)await group.locator(':scope > summary').click()
    const card=group.locator('.practice-card').filter({has:page.getByText('07. Снимок завершения '+number,{exact:true})})
    await card.locator(':scope > summary').click()
    await card.locator('.practice-answer > summary').click()
    await expect(card.locator('.practice-answer .markdown')).toContainText(guard)
    const [download]=await Promise.all([page.waitForEvent('download'),group.getByRole('link',{name:'Скачать решения',exact:true}).click()])
    const file=await download.path()
    expect(readFileSync(file)).toEqual(readFileSync('public-content/lesson-packs/game-03/'+number+'/tasks-solutions.zip'))
    expect(execFileSync('unzip',['-p',file,'07-Решение.md'],{encoding:'utf8'})).toContain(guard)
  })
}

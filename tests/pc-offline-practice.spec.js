import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import native from '../src/native-project-downloads.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

for (const [lesson,id] of Object.entries({
  15:'pc-user-drive-1MmKt0m_RT7G1fCvkHGC0uVMOwVkv80ZK',
  16:'pc-user-drive-1HtAoehS8gg-XUBU5Q0jK7jrfTmwSA6p7',
  24:'pc-user-drive-1VBxZL4tO1UOJ4aItB-y4p7EOyyQ2ID1m',
  26:'pc-user-drive-1C5DcG97SWwGdeRCPHvXslFA3wl3U7hnL',
})) {
  test('PC offline practice downloads every native file and full ZIP: lesson '+lesson,async({page})=>{
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.goto('./#/course/pc-user/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    const card=group.locator('.practice-card')
    await card.locator(':scope > summary').click()
    const [[archive,files]]=Object.entries(native[id])
    expect(files[0].path).toMatch(/-starter\.txt$/)
    const archiveLink=card.getByRole('link',{name:'Скачать полный комплект (.zip)',exact:true})
    const [download]=await Promise.all([page.waitForEvent('download'),archiveLink.click()])
    const archivePath=await download.path()
    expect(readFileSync(archivePath)).toEqual(readFileSync('public-content/'+archive))
    expect(execFileSync('unzip',['-t',archivePath],{encoding:'utf8'})).toContain('No errors detected')
    for (const [i,{label,path}] of files.entries()){
      const link=card.locator('a[download]').nth(i)
      await expect(link).toHaveText(label)
      const [d]=await Promise.all([page.waitForEvent('download'),link.click()])
      const basename=path.split('/').at(-1)
      const actual=readFileSync(await d.path())
      expect(d.suggestedFilename()).toBe(basename)
      expect(actual).toEqual(readFileSync('public-content/'+path))
      const group16=lesson==='16'&&['bridge.png','lighthouse.png','museum-order.txt'].includes(basename)
      expect(actual).toEqual(execFileSync('unzip',['-p',archivePath,'solution/'+(group16?'ready/':'')+basename]))
    }
    const condition=card.getByRole('link',{name:'Скачать условие',exact:true})
    const [md]=await Promise.all([page.waitForEvent('download'),condition.click()])
    expect(readFileSync(await md.path())).toEqual(readFileSync('public-content/'+archive.replace('project-solutions.zip','project.md')))
  })
}

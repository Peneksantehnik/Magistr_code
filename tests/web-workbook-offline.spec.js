import {test, expect} from '@playwright/test'
import {execFileSync} from 'node:child_process'
import {mkdirSync,mkdtempSync,readFileSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {pathToFileURL} from 'node:url'

for(const [folder,stem,heading,exportFile] of [
  ['web-03/13','afisha-workbook','Рабочий лист редактора афиши','afisha-work.txt'],
  ['web-08/37','defense-workbook','Репетиция защиты: до, действие, после','scenario.txt']
]){
  test(stem+' works from the extracted offline ZIP',async({page,context})=>{
    const dir=mkdtempSync(join(tmpdir(),'magistr-offline-workbook-'))
    try{
      const payload='public-content/lesson-packs/'+folder+'/'+stem
      mkdirSync(join(dir,'work'))
      execFileSync('unzip',['-q',payload+'-offline.zip','-d',join(dir,'work')])
      const saved=join(dir,'work',stem+'.html')
      expect(readFileSync(saved)).toEqual(readFileSync(payload+'.html'))
      await context.setOffline(true)
      await page.goto(pathToFileURL(saved).href)
      await expect(page.getByRole('heading',{level:1})).toHaveText(heading)
      const fields=page.getByRole('textbox')
      for(let i=0;i<await fields.count();i++)await fields.nth(i).fill('Проверено офлайн '+(i+1))
      const [download]=await Promise.all([page.waitForEvent('download'),page.getByRole('button',{name:/^Скачать/}).first().press('Enter')])
      expect(download.suggestedFilename()).toBe(exportFile)
      expect(readFileSync(await download.path(),'utf8')).toContain('Проверено офлайн 1')
    } finally {rmSync(dir,{recursive:true,force:true})}
  })
}

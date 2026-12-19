import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import native from '../src/native-project-downloads.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

for(const [id,entry] of Object.entries(native)){
  test('native project leads with its directly usable file: '+id,async({page})=>{
    const slug=id.split(/-drive-|-lesson-/)[0]
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.setViewportSize({width:390,height:844})
    await page.goto('./#/course/'+slug+'/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    await group.locator('.practice-card > summary').click()
    const files=Object.values(entry)[0]
    for(const [i,asset] of files.entries()){
      const link=group.locator('a[download]').nth(i)
      await expect(link).toHaveText(asset.label)
      const [d]=await Promise.all([page.waitForEvent('download'),link.click()])
      expect(d.suggestedFilename()).toBe(asset.path.split('/').at(-1))
      expect(readFileSync(await d.path())).toEqual(readFileSync('public-content/'+asset.path))
    }
    await expect(group.getByRole('link',{name:'Скачать полный комплект (.zip)',exact:true})).toBeVisible()
    if(slug==='web-development'){
      const [popup]=await Promise.all([page.waitForEvent('popup'),group.getByRole('link',{name:'Посмотреть результат',exact:true}).click()])
      await expect(popup.getByRole('heading',{level:1})).toHaveText(id.endsWith('-2')?'Карманное небо Pocket Sky':'Перед вечерним эфиром')
      await popup.close()
    }
    expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
  })
}

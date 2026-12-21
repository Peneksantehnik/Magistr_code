import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
import packs from '../src/unity-browser-supplements.json' with {type:'json'}

for (const [id,files] of Object.entries(packs)) {
  const n=Number(files.source.match(/lesson-(\d+)-editable/)[1])
  test('Unity '+n+' checked browser supplement preserves the original brief',async({page})=>{
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.goto('./#/course/unity-development/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    const card=group.locator('.practice-card').filter({hasText:'Готовой сцены Unity'})
    await card.locator(':scope > summary').click()
    const download=async(label,path)=>{
      const link=card.getByRole('link',{name:label,exact:true})
      await expect(link).toHaveAttribute('href',path)
      const [d]=await Promise.all([page.waitForEvent('download'),link.click()])
      const local=await d.path()
      expect(readFileSync(local)).toEqual(readFileSync('public-content/'+path))
      return local
    }
    const archive=await download(files.editable?'Скачать исходники C# и тренажёр (.zip)':'Скачать офлайн-тренажёр (.zip)',files.source)
    const old=await download('Скачать исходное описание (.zip)',files.original)
    expect(execFileSync('unzip',['-p',archive,'README.md'])).toEqual(execFileSync('unzip',['-p',old,'README.md']))
    const edit=card.getByRole('link',{name:'Скачать отдельный файл с правилами (.cs)',exact:true})
    if(files.editable)await download('Скачать отдельный файл с правилами (.cs)',files.editable)
    else {await expect(edit).toHaveCount(0);await expect(card.getByText('Готовой сцены Unity и исходников C# нет.',{exact:false})).toBeVisible()}
    const demo=card.getByRole('link',{name:'Открыть браузерный тренажёр',exact:true})
    await expect(demo).toHaveAttribute('href',files.lab)
    const [pop]=await Promise.all([page.waitForEvent('popup'),demo.click()])
    await expect(pop.locator('h1')).toBeVisible()
    await pop.close()
  })
}

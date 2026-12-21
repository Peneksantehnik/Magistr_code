import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import supplements from '../src/unity-rehearsal-supplements.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

const headings = {25:'Пост наблюдения: окно открыток',26:'Ущелье на закате',27:'Спринт исправлений',28:'Демо площадки: репетиция'}
for(const [id,files] of Object.entries(supplements)){
  const n=Number(files.source.match(/lesson-(\d+)-editable/)[1])
  test('Unity '+n+' editable files are served exactly and the learner model opens',async({page})=>{
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.goto('./#/course/unity-development/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    const card=group.locator('.practice-card').filter({has:page.getByText('Готовой сцены Unity нет.',{exact:false})})
    await card.locator(':scope > summary').click()
    if(n===25)await expect(card.getByText(/Мирный стенд таймеров/)).toBeVisible()
    if(n===28)await expect(card.getByText(/Кадры в архиве сделаны в браузере/)).toBeVisible()
    const bytes=async(label,name)=>{
      const link=card.getByRole('link',{name:label,exact:true})
      await expect(link).toHaveAttribute('href',name)
      const [d]=await Promise.all([page.waitForEvent('download'),link.click()])
      const local=await d.path()
      expect(d.suggestedFilename()).toBe(name.split('/').at(-1))
      expect(readFileSync(local)).toEqual(readFileSync('public-content/'+name))
      return local
    }
    const archive=await bytes(n===28?'Скачать комплект для репетиции (.zip)':'Скачать исходники C# и тренажёр (.zip)',files.source)
    await bytes(n===28?'Скачать редактируемый план показа (.md)':'Скачать отдельный файл с правилами (.cs)',files.editable)
    const legacy=await bytes('Скачать исходное описание (.zip)',files.original)
    expect(execFileSync('unzip',['-p',archive,'README.md'])).toEqual(execFileSync('unzip',['-p',legacy,'README.md']))
    expect(execFileSync('unzip',['-p',archive,'solution/browser-lab.html'])).toEqual(readFileSync('public-content/'+files.lab))
    const [pop]=await Promise.all([page.waitForEvent('popup'),card.getByRole('link',{name:'Открыть браузерный тренажёр',exact:true}).click()])
    await expect(pop.locator('h1')).toHaveText(headings[n])
    await pop.close()
  })
}

import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
import files from '../src/lesson-downloads.json' with {type:'json'}
const projects={
  'pc-user-drive-1eGJvLzHgHKshDMFZoFnyEoOmgznIggB2':'Как проверить макет',
  'pc-user-drive-1VLSXM-cy0hyY8Bb6UicXLeSKU87gdkkN':'Файл на сдачу',
}
for(const [id,title] of Object.entries(projects)){
  test('PowerPoint '+title+' downloads a real editable project',async({page})=>{
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.setViewportSize({width:390,height:844})
    await page.goto('./#/course/pc-user/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    await group.locator('.practice-card > summary').click()
    await expect(group.locator('.practice-card > summary')).toContainText(title)
    for(const [i,[key,label]] of [['project','Скачать заготовку проекта (.pptx)'],['example','Скачать готовый пример (.pptx)']].entries()){
      const link=group.locator('a[download]').nth(i)
      await expect(link).toHaveText(label)
      const [d]=await Promise.all([page.waitForEvent('download'),link.click()])
      const file=files[id][key]
      expect(d.suggestedFilename()).toBe(file.split('/').at(-1))
      expect(readFileSync(await d.path())).toEqual(readFileSync('public-content/'+file))
    }
    await expect(group.getByRole('link',{name:'Скачать условие',exact:true})).toBeVisible()
    const tasks=page.locator('[data-lesson-disclosure=group-tasks]')
    await tasks.locator(':scope > summary').click()
    if(files[id].practice){
      await expect(tasks.getByRole('link',{name:'Скачать задания в PowerPoint (.pptx)',exact:true})).toHaveAttribute('href',files[id].practice)
    }else{
      await expect(tasks.getByRole('link',{name:'Скачать все задания',exact:true})).toBeVisible()
    }
    expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
  })
}

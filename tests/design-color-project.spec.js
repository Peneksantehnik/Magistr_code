import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'

test('Color project downloads an editable starter before its visual example and complete ZIP',async({page})=>{
  await page.goto('./#/course/design/lesson/design-drive-1lkyvbbkzZjmvUq11q1Fce6YHQVroB5fx?section=projects')
  const project=page.locator('[data-lesson-disclosure=group-projects] .practice-card').first()
  await project.locator(':scope > summary').click()
  const links=project.locator('a[download]').filter({visible:true})
  await expect(links.first()).toHaveText('Скачать заготовку медиатеки (.svg)')
  for(const [label,name] of [
    ['Скачать заготовку медиатеки (.svg)','palette-starter.svg'],
    ['Скачать пример дневной и вечерней палитры (.svg)','palette-example.svg'],
    ['Скачать полный комплект (.zip)','project-solutions.zip']
  ]){
    const link=project.getByRole('link',{name:label,exact:true})
    const [download]=await Promise.all([page.waitForEvent('download'),link.click()])
    expect(download.suggestedFilename()).toBe(name)
    expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/lesson-packs/design-02/06/'+name))
  }
})

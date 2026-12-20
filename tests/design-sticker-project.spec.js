import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'

test('Sticker project downloads an editable starter before its visual example and complete ZIP',async({page})=>{
  await page.goto('./#/course/design/lesson/design-drive-153u4h4lkxNajDL3GFZCt8sBUP3fXQ02g?section=projects')
  const project=page.locator('[data-lesson-disclosure=group-projects] .practice-card').first()
  await project.locator(':scope > summary').click()
  const links=project.locator('a[download]').filter({visible:true})
  await expect(links.first()).toHaveText('Скачать заготовку шлема (.svg)')
  for(const [label,name] of [
    ['Скачать заготовку шлема (.svg)','space-shift-starter.svg'],
    ['Скачать векторный лист стикеров (.svg)','space-shift-example.svg'],
    ['Скачать чёрно-белую проверку (.png)','preview-64-gray.png'],
    ['Скачать полный комплект (.zip)','project-solutions.zip']
  ]){
    const link=project.getByRole('link',{name:label,exact:true})
    const [download]=await Promise.all([page.waitForEvent('download'),link.click()])
    expect(download.suggestedFilename()).toBe(name)
    expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/lesson-packs/design-05/21/'+name))
  }
})

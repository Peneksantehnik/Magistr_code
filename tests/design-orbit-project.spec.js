import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'

test('Orbit project downloads an editable starter before its visual example and complete ZIP',async({page})=>{
  await page.goto('./#/course/design/lesson/design-drive-1_c5Ra2kc-thkgcfNvZPSQ6HNK3-lsZ3_?section=projects')
  const project=page.locator('[data-lesson-disclosure=group-projects] .practice-card').first()
  await project.locator(':scope > summary').click()
  const links=project.locator('a[download]').filter({visible:true})
  await expect(links.first()).toHaveText('Скачать заготовку эмблемы (.svg)')
  for(const [label,name] of [
    ['Скачать заготовку эмблемы (.svg)','orbit-starter.svg'],
    ['Скачать векторный пример (.svg)','orbit-example.svg'],
    ['Скачать готовую эмблему (.png)','orbit-example.png'],
    ['Скачать полный комплект (.zip)','project-solutions.zip']
  ]){
    const link=project.getByRole('link',{name:label,exact:true})
    const [download]=await Promise.all([page.waitForEvent('download'),link.click()])
    expect(download.suggestedFilename()).toBe(name)
    expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/lesson-packs/design-02/07/'+name))
  }
})

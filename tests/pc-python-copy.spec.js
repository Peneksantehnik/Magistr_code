import {test,expect} from '@playwright/test'

const cases=[
 ['1sHr9B_vPo1YabRgpD5VX0aWbkocnZjy3','extra',1,0,'minutes = int(input("Минуты: "))\nhours = minutes // 60\nleft = minutes % 60\nprint(hours, "ч", left, "мин")'],
 ['1TLUNUIj4cIu80A917i82jaGFyUJEhtYY','tasks',2,1,'n = int(input("Карточек: "))\nif n % 2 == 0:\n    print("Можно по два")\nelse:\n    print("Останется", n % 2)'],
]

for(const [id,group,index,nearby,source] of cases) {
  test('PC Python solution keeps exact line breaks and indentation: '+group,async ({page})=>{
    await page.setViewportSize({width:390,height:844})
    await page.goto('./#/course/pc-user/lesson/pc-user-drive-'+id)
    await page.locator('[data-lesson-disclosure="group-'+group+'"] > summary').click()
    const open=async n=>{
      const name=group+'-'+n
      await page.locator('[data-lesson-disclosure="card-'+name+'"] > summary').click()
      const answer=page.locator('[data-lesson-disclosure="answer-'+name+'"]')
      await answer.locator(':scope > summary').click()
      return answer
    }
    const answer=await open(index)
    const code=answer.locator('pre > code.language-python')
    await expect(code).toBeVisible()
    expect(await code.innerText()).toBe(source+'\n')
    expect(await code.evaluate(el=>getComputedStyle(el).whiteSpace)).toMatch(/^pre/)
    const other=await open(nearby)
    await expect(other.locator('.markdown > p').first()).toBeVisible()
    await expect(other.locator('pre')).toHaveCount(0)
  })
}

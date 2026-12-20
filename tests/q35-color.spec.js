import {test, expect} from '@playwright/test'

test('Color Game gives the verified Hue route and a non-timed alternative',async({page})=>{
  await page.goto('./#/material/design/design-color-method')
  await expect(page.getByRole('heading',{name:'Color Game',exact:true})).toBeVisible()
  await expect(page.getByText('После пяти попыток можно остановиться на экране Saturation.',{exact:false})).toBeVisible()
  await expect(page.getByText('Если цвет или таймер мешают',{exact:false})).toBeVisible()
  await page.getByText('Язык и условия доступа',{exact:true}).click()
  await expect(page.getByText('Дальнейшие этапы и экспериментальный Color blind assist не проверены.',{exact:false})).toBeVisible()
  await expect(page.locator('a[href="https://color.method.ac/"]').first()).toBeVisible()
})

test('Unity contact activity gives the verified pair of settings and a paper alternative',async({page})=>{
  await page.goto('./#/material/unity-development/unity-feel-hitstop-visibility')
  await expect(page.getByRole('heading',{name:'Game feel: пауза кадра без дрожания экрана',exact:true})).toBeVisible()
  await expect(page.getByText('Повтори при 90 мс.',{exact:false})).toBeVisible()
  await expect(page.getByText('нарисуй три кадра контакта на бумаге',{exact:false})).toBeVisible()
  await page.getByText('Язык и условия доступа',{exact:true}).click()
  await expect(page.getByText('В гостевом браузере проверены переключатель Juice',{exact:false})).toBeVisible()
})

test('Blockly Maze brief starts with the two verified routes, not an unavailable loop',async({page})=>{
  await page.goto('./#/material/game-development/game-blockly-maze')
  await expect(page.getByRole('heading',{name:'Blockly Maze: от поворотов к правилу',exact:true})).toBeVisible()
  await expect(page.getByText('На втором уровне сначала проведи путь пальцем и отметь оба поворота.',{exact:false})).toBeVisible()
  await page.getByText('Язык и условия доступа',{exact:true}).click()
  await expect(page.getByText('Проверены два уровня:',{exact:false})).toBeVisible()
})

for (const [route,title] of [
  ['design/design-shape-type','Shape Type'],
  ['pc-user/shape-type-letter-contour','Shape Type: подправь контур буквы'],
]){
  test('Shape Type card offers the guest contour comparison: '+route,async({page})=>{
    await page.goto('./#/material/'+route)
    await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible()
    await expect(page.getByText('Compare',{exact:false}).first()).toBeVisible()
    await expect(page.locator('a[href="https://shape.method.ac/"]').first()).toBeVisible()
    await page.getByText('Язык и условия доступа',{exact:true}).click()
    await expect(page.getByText('В обеих пробах индикатор показал 0%',{exact:false})).toBeVisible()
  })
}

test('Magna-Puzzle replaces a download-only game and gives a checked browser route',async({page})=>{
  await page.goto('./#/material/game-development/game-more-magnet-safe-lesson')
  await expect(page.getByRole('heading',{name:'Magna-Puzzle: сначала попробуй, потом реши',exact:true})).toBeVisible()
  await expect(page.getByRole('link',{name:'Открыть упражнение'})).toHaveAttribute('href','https://man-o-valor.itch.io/magna-puzzle')
  await expect(page.getByText('цифра 1 стала зелёной',{exact:false}).first()).toBeVisible()
  await page.getByText('Язык и условия доступа',{exact:true}).click()
  await expect(page.getByText('Остальные уровни и школьная сеть не проверены.',{exact:false})).toBeVisible()
  await expect(page.locator('a[href*="untitled-magnet-game"]')).toHaveCount(0)
})

test('Unity easing activity compares two verified timings with equal endpoints',async({page})=>{
  await page.goto('./#/material/unity-development/unity-math-curves-ui')
  await expect(page.getByRole('heading',{name:/CSS Easing Demo:/})).toBeVisible()
  await expect(page.getByText('Duration — 3 секунды.',{exact:false})).toBeVisible()
  await expect(page.getByRole('link',{name:'Открыть упражнение'})).toHaveAttribute('href','https://jvinhit.github.io/tools/css-easing-demo/')
  await page.getByText('Язык и условия доступа',{exact:true}).click()
  await expect(page.getByText('оба бегунка оказались в одной позиции.',{exact:false})).toBeVisible()
  await page.locator('.resource-hint summary').click()
  await expect(page.getByText('сравни неподвижные схемы',{exact:false})).toBeVisible()
})

test('Formula Lab guide explains how to commit the criterion and check results',async({page})=>{
  await page.goto('./#/material/pc-user/formula-lab-change-one-condition')
  await expect(page.getByRole('heading',{name:'Formula Lab: измени один критерий',exact:true})).toBeVisible()
  await expect(page.getByText('East — 1515,25',{exact:false})).toBeVisible()
  await expect(page.getByText('West — 2301,67',{exact:false})).toBeVisible()
  await page.locator('.resource-hint summary').click()
  await expect(page.getByText('не завершает ввод: нажми Enter',{exact:false})).toBeVisible()
  await expect(page.getByRole('link',{name:'Открыть упражнение'})).toHaveAttribute('href','https://spreadsheetpractice.com/lab')
})

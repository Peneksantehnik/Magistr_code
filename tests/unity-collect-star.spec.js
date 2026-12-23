import {test,expect} from '@playwright/test';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const file='public-content/courses/unity-development/materials/unity-development-7106/collect-one-star.html';
test('Roll-a-Ball material retains the Unity Learn course and exact offline model',async({page})=>{
 await page.goto('./#/material/unity-development/unity-unity-collect-separate');
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://learn.unity.com/course/roll-a-ball?version=6.0');
 const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать «Шарик и одна звезда» (.html)',exact:true}).click()]);
 expect(readFileSync(await d.path())).toEqual(readFileSync(file));
})
for(const width of [320,1000])test('one star is counted only once and reset restores it, '+width,async({page,context})=>{
 await context.setOffline(true);await page.setViewportSize({width,height:800});
 const requests=[];page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url())});
 await page.goto(pathToFileURL(resolve(file)).href);
 const status=page.getByRole('status'), table=page.getByRole('table'), board=page.getByRole('group',{name:/Игровое поле/});
 await expect(status).toHaveText('Шарик на старте. Очки: 0.');
 await board.press('ArrowUp');await board.press('ArrowRight');
 await page.getByRole('button',{name:'Вправо',exact:true}).click();
 await expect(status).toHaveText('Нет контакта. Очки: 0.');
 await expect(board.getByText('Звезда',{exact:true})).toHaveCount(1);
 await page.getByRole('button',{name:'Вниз',exact:true}).click();
 await expect(status).toHaveText('Первый сбор. Очки: 1.');
 await expect(board.getByText('Звезда',{exact:true})).toHaveCount(0);
 await board.press('ArrowUp');await board.press('ArrowDown');
 await expect(status).toHaveText('Клетка уже пуста. Очки: 1.');
 await expect(table.getByRole('row').last()).toHaveText(/Клетка уже пустаСобрана1/);
 await expect(table.getByRole('row')).toHaveCount(6);
 await board.press('ArrowRight');await expect(status).toHaveText('Край поля. Очки: 1.');
 await page.getByRole('button',{name:'Начать заново',exact:true}).click();
 await expect(status).toHaveText('Шарик на старте. Очки: 0.');
 await expect(board.getByText('Звезда',{exact:true})).toHaveCount(1);
 await expect(table.getByRole('row')).toHaveCount(1);
 await board.press('ArrowRight');await board.press('ArrowRight');
 await expect(status).toHaveText('Первый сбор. Очки: 1.');
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
 expect(requests).toEqual([]);
})

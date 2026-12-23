import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
const root='public-content/courses/pc-user/materials/pc-user-0215/';
test('sort-and-filter lesson keeps Witsy and downloads real Excel workbooks', async ({page})=>{
 await page.goto('./#/material/pc-user/witsy-keep-rows');
 const main=page.locator('main');
 await expect(main.getByText(/В Sort & filter walkthrough пройди Lesson/)).toBeVisible();
 await main.getByText("Подсказка или усложнение",{exact:true}).click();
 await expect(main.getByText(/школьной ярмарки/).first()).toBeVisible();
 await expect(main.locator('a[href="https://witsy.io/practice/sort-filter"]').first()).toBeVisible();
 const starter=main.getByRole('link',{name:'Скачать заготовку ярмарки (.xlsx)',exact:true});
 const example=main.getByRole('link',{name:'Скачать пример ярмарки (.xlsx)',exact:true});
 for (const [link,name] of [[starter,'school-fair-sort-starter.xlsx'],[example,'school-fair-sort-example.xlsx']]) {
  const [d]=await Promise.all([page.waitForEvent('download'),link.click()]);
  expect(d.suggestedFilename()).toBe(name);
  expect(readFileSync(await d.path())).toEqual(readFileSync(root+name));
 }
});

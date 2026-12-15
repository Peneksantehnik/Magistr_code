import {defineConfig} from '@playwright/test'
const baseURL=process.env.SITE_URL||'http://127.0.0.1:4173/magistr-code-library/'
export default defineConfig({
  testDir:'tests', workers:2, timeout:90000, reporter:'list',
  use:{baseURL,launchOptions:{executablePath:process.env.CHROMIUM_PATH||undefined},viewport:{width:1366,height:850}},
  webServer:process.env.SITE_URL?undefined:{command:'python3 tests/server.py',url:baseURL,timeout:10000},
})

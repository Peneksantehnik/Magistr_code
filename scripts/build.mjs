import {build} from 'esbuild'
import {cpSync, mkdirSync, readFileSync, writeFileSync, readdirSync, rmSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {execFileSync} from 'node:child_process'

const read = p => readFileSync(p, 'utf8')
const stage = process.argv.includes('--test-demos')
const approved = JSON.parse(read('src/runner/approved.json'))
const demos = {}
const interactive = JSON.parse(read('src/runner/interactive.json'))
const inputPrograms=JSON.parse(read('src/runner/inputs.json'))
for (const m of JSON.parse(read('public-content/data/materials.json'))) {
  if (inputPrograms[m.id]) {
    const path=m.solutionPaths[0]
    const sha=createHash('sha256').update(readFileSync('public-content/'+path)).digest('hex')
    if(stage || interactive[m.id]===sha)demos[m.id]={sha,path,stdin:true}
  }
  if (m.demo.type !== 'pyodide') continue
  const code = readFileSync('public-content/'+m.demo.path)
  const sha = createHash('sha256').update(code).digest('hex')
  const differs = !code.equals(readFileSync('public-content/'+m.solutionPaths[0]))
  if (approved[m.id] === sha || stage) {
    demos[m.id] = {sha, differs, path:m.demo.path}
    if (differs && ['python-0021','python-0022'].includes(m.id)) {
      const path=m.solutionPaths[0]
      const actual=createHash('sha256').update(readFileSync('public-content/'+path)).digest('hex')
      if (stage || interactive[m.id]===actual) demos[m.id].interactive={sha:actual,path}
    }
  }
}
rmSync('dist',{recursive:true,force:true})
cpSync('public-content','dist',{recursive:true})
const candidates=JSON.parse(execFileSync('python3',['scripts/practice.py']))
const practice=JSON.parse(read('src/runner/practice.json'))
const tasks=JSON.parse(read('dist/practice/index.json'))
for(const t of tasks){
  const sha=candidates[t.id]
  if(sha && (stage || practice[t.id]===sha)){
    demos[t.id]={sha,path:t.folder+t.id+'.py',practice:true}
  }
}
if(!stage && Object.keys(practice).some(k=>!demos[k]?.practice))throw Error('Practice code changed. Repeat browser tests.')
if(!stage && Object.keys(interactive).some(k=>!demos[k]?.stdin&&!demos[k]?.interactive))
  throw Error('Interactive source changed. Repeat browser tests.')
const buttons=Object.fromEntries(Object.entries(demos).map(([k,d])=>[k,d.practice?true:d]))
mkdirSync('dist/vendor/python',{recursive:true})
for (const name of ['pyodide.mjs','pyodide.asm.mjs','pyodide.asm.wasm','pyodide-lock.json','python_stdlib.zip']) {
  cpSync('node_modules/pyodide/'+name,'dist/vendor/python/'+name)
}
for (const lang of ['latin','cyrillic']) {
  cpSync('node_modules/@fontsource-variable/inter/files/inter-'+lang+'-wght-normal.woff2','dist/vendor/'+lang+'.woff2')
}
cpSync('licenses','dist/vendor/licenses',{recursive:true})
for (const dep of ['@fontsource-variable/inter','lucide','markdown-it','highlight.js','entities','mdurl','linkify-it','uc.micro','punycode.js','argparse']) {
  const dir='node_modules/'+dep+'/'
  const name=readdirSync(dir).find(n=>/^license/i.test(n))
  if (name) cpSync(dir+name,'dist/vendor/licenses/'+dep.split('/').pop()+'.txt')
}
const result = await build({
  entryPoints: {main:'src/main.js',worker:'src/runner/worker.js',styles:'src/styles/site.css'},
  minify:true, bundle:true, splitting:true, format:'esm', target:'es2022',
  outdir:'dist/app', entryNames:'[name]-[hash]', metafile:true, define:{__DEMOS__:JSON.stringify(buttons),__WORKER_ENTRIES__:JSON.stringify(demos)},
  external:['../vendor/*'],legalComments:'eof'
})
let html=read('src/index.html')
const revision=process.env.GITHUB_SHA
if (/^[a-f0-9]{40}$/.test(revision)) {
  html=html.replace('<title>', `<meta name="revision" content="${revision}">\n  <title>`)
}
for (const [name,meta] of Object.entries(result.metafile.outputs)) {
  if (meta.entryPoint && !name.includes('chunk-')) {
    const key=name.split('/').pop().split('-')[0]
    html=html.replace('@'+key+'@',name.slice(5))
  }
}
writeFileSync('dist/index.html',html)
writeFileSync('dist/.nojekyll','')
execFileSync('python3',['scripts/validate.py','--dist'],{stdio:'inherit'})
if (stage) console.warn('Local integration build only. Do not publish.')

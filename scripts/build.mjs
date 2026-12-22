import {build} from 'esbuild'
import {cpSync, mkdirSync, readFileSync, writeFileSync, readdirSync, rmSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {execFileSync} from 'node:child_process'
import {resourceSlots} from '../src/resource-slots.js'

const read = p => readFileSync(p, 'utf8')
const stage = process.argv.includes('--test-demos')
const approved = JSON.parse(read('src/runner/approved.json'))
const items=JSON.parse(read('public-content/data/materials.json'))
const configured=JSON.parse(read('src/sheet-config.json')).managedResourceIds??[]
const slots=resourceSlots(items,new Set(configured))
if(slots.length!==configured.length)throw Error('Unknown, duplicate, or nonresource managed ID')
const migrated=new Set(slots.map(m=>m.id))
const demos = {}
for (const m of items) {
  if (m.demo.type !== 'pyodide') continue
  const code = readFileSync('public-content/'+m.demo.path)
  const sha = createHash('sha256').update(code).digest('hex')
  const differs = !code.equals(readFileSync('public-content/'+m.solutionPaths[0]))
  if (approved[m.id] === sha || stage) demos[m.id] = {sha, differs, path:m.demo.path}
}
for (const [id,run] of Object.entries(JSON.parse(read('src/lesson-project-runs.json')))) {
  if(Object.hasOwn(demos,id))throw Error('Lesson runner ID collides with material')
  demos[id]={sha:run.sha,path:run.path,inputs:run.inputs,differs:false}
}
rmSync('dist',{recursive:true,force:true})
cpSync('public-content','dist',{recursive:true})
if (slots.length)writeFileSync('dist/data/materials.json',JSON.stringify(items.filter(m=>!migrated.has(m.id))))
cpSync('src/favicon.svg','dist/favicon.svg')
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
const lessonBlocks={}
for(const name of readdirSync('public-content/lesson-packs').filter(n=>/^(?:block|web|pc|design|game|unity)-\d{2}\.json$/.test(n)).sort()){
  const manifest=JSON.parse(read('public-content/lesson-packs/'+name))
  for(const id of Object.keys(manifest.lessons)){
    if(Object.hasOwn(lessonBlocks,id))throw Error('Lesson appears in more than one pack: '+id)
    lessonBlocks[id]=name.slice(0,-5)
  }
}
const pcTextPreviews={}
for(const entries of Object.values(JSON.parse(read('src/native-project-downloads.json')))){
  for(const [archive,assets] of Object.entries(entries)){
    if(!/^lesson-packs\/(?:pc-01\/0[1-4]|pc-02\/(?:07|08|10)|pc-03\/15|pc-04\/16|pc-05\/24|pc-06\/(?:26|29|30))\/project-solutions\.zip$/.test(archive))continue
    for(const {path} of assets){
      if(!/^lesson-packs\/pc-\d\d\/\d\d\/[a-z0-9-]+\.txt$/.test(path)||path.replace(/[^/]+$/,'project-solutions.zip')!==archive)continue
      const content=read('public-content/'+path)
      if(!content.trim()||Buffer.byteLength(content)>8192)throw new Error('Invalid PC text preview: '+path)
      pcTextPreviews[path]=content
    }
  }
}
const documentArchives=execFileSync('python3',['scripts/document_archives.py'],{encoding:'utf8'}).trim()
const result = await build({
  entryPoints: {main:'src/main.js',worker:'src/runner/worker.js',styles:'src/styles/site.css'},
  minify:true, bundle:true, splitting:true, format:'esm', target:'es2022',
  outdir:'dist/app', entryNames:'[name]-[hash]', metafile:true, define:{__DEMOS__:JSON.stringify(demos),__RESOURCE_SLOTS__:JSON.stringify(slots),__LESSON_BLOCKS__:JSON.stringify(lessonBlocks),__DOCUMENT_ARCHIVES__:documentArchives,__PC_TEXT_PREVIEWS__:JSON.stringify(pcTextPreviews)},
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

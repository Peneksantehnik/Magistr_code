import {mount as mountProjectRun} from './runner/controller.js'
import {db,load,refreshSheet,packStatus,ensureLessonPack} from './model.js'
import {bindHealthLab} from './components/health-lab.js'
import {lessonPage} from './components/lesson.js'
import {home,course,listing,results,controls} from './components/browse.js'
import {detail,bindDetail} from './components/detail.js'
import {icon,catalog} from './components/ui.js'
const main=document.querySelector('main')
const nav=document.querySelector('#nav')
let cleanup,params={},pending,autorun,shownMaterial
const scrolls=new Map()
function detailItem(hash){
  const [page,course,slug]=(hash.split('?')[0]||'').slice(2).split('/')
  if(page!=='material'||!slug)return
  const courseId=db.courses?.find(c=>c.slug===course)?.id
  return db.items?.find(row=>row.courseId===courseId&&row.slug===slug)
}
history.scrollRestoration='manual'

function route({preserve=false}={}){
  const y=window.scrollY
  const healthLab=preserve?main.querySelector('[data-health-lab]'):null
  const oldProjectRun=preserve?main.querySelector('[data-project-run]'):null
  const oldCleanup=cleanup
  const disclosures=preserve?[...main.querySelectorAll('details[data-lesson-disclosure]')]:[]
  const disclosureStates=new Map(disclosures.map(item=>[item.dataset.lessonDisclosure,item.open]))
  const focusedSummary=disclosures.find(item=>item.firstElementChild===document.activeElement)?.dataset.lessonDisclosure
  if(!oldProjectRun)cleanup?.()
  cleanup=null
  clearTimeout(pending)
  const hash=location.hash||'#/'
  const [path,query]=hash.slice(2).split('?')
  const [page,slug,id,lessonId]=path.split('/')
  const l=id==='lesson'&&db.lessons&&db.lessonPages.find(row=>encodeURIComponent(row.id)===lessonId||row.id===lessonId)
  const c=db.courses.find(x=>x.slug===slug)
  params=Object.fromEntries(new URLSearchParams(query))
  nav.innerHTML=`<a href="#/" ${!page||page==='course'?'aria-current="page"':''}>Курсы</a>
    <a href="#/catalog" ${page==='catalog'&&!params.q?'aria-current="page"':''}>Каталог</a>
    <a href="#/catalog" class="top-search" data-search-jump>${icon('Search',15)}Поиск</a>`
  const m=detailItem(hash)
  shownMaterial=JSON.stringify(m)
  main.style.setProperty('--accent','#1751d0')
  main.classList.toggle('lesson-view',page==='course'&&!!c&&l?.courseId===c.id)
  const back=(history.state?.from?.startsWith('#/catalog')&&history.state.from)||catalog({course:c?.id})
  if(!page)main.innerHTML=home()
  else if(page==='course'&&c&&l?.courseId===c.id){
    const status=packStatus(l.id)
    main.innerHTML=lessonPage(c,l,params.section,status)
    if(status==='loading')refreshLesson(l.id,hash)
  }
  else if(page==='course'&&c&&!lessonId)main.innerHTML=course(c,id==='categories')
  else if(page==='catalog')main.innerHTML=listing(params)
  else if(m){
    main.innerHTML=detail(m,back)
    cleanup=bindDetail(m,autorun===hash)
  }else main.innerHTML='<h1>Страница не найдена</h1><a href="#/catalog">Открыть каталог</a>'
  const currentProjectRun=main.querySelector('[data-project-run]')
  if(oldProjectRun&&currentProjectRun?.dataset.projectRun===oldProjectRun.dataset.projectRun){
    currentProjectRun.replaceWith(oldProjectRun)
    cleanup=oldCleanup
  }else{
    if(oldProjectRun)oldCleanup?.()
    if(currentProjectRun)cleanup=mountProjectRun({id:currentProjectRun.dataset.projectRun},false,currentProjectRun)
  }
  const newHealthLab=main.querySelector('[data-health-lab]')
  if(healthLab&&newHealthLab)newHealthLab.replaceWith(healthLab)
  else bindHealthLab(newHealthLab)
  autorun=null
  document.title=main.querySelector('h1').textContent+' · Магистр Кода'
  for(const item of main.querySelectorAll('details[data-lesson-disclosure]')){
    const key=item.dataset.lessonDisclosure
    if(disclosureStates.has(key))item.open=disclosureStates.get(key)
    if(key===focusedSummary)item.firstElementChild.focus({preventScroll:true})
  }
  if(!preserve)main.focus({preventScroll:true})
  window.scrollTo(0,preserve?y:scrolls.get(hash)||0)
}
let pendingLesson
function refreshLesson(id,hash,retry=false){
  if(pendingLesson?.id===id&&!retry){
    pendingLesson.hash=hash
    return
  }
  const task={id,hash}
  pendingLesson=task
  ensureLessonPack(id,{retry}).then(updated=>{
    if(pendingLesson!==task)return
    pendingLesson=null
    if(updated&&location.hash===task.hash)route({preserve:true})
  })
}
document.addEventListener('click',e=>{
  if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return
  const a=e.target.closest('a[href^="#"]')
  if(!a)return
  e.preventDefault()
  if(a.hash==='#main'){main.focus();return}
  if(a.dataset.start)autorun=a.hash
  const from=location.hash
  if(from.startsWith('#/catalog')&&a.hash.startsWith('#/material/'))scrolls.set(from,window.scrollY)
  else if(!from.startsWith('#/material/'))scrolls.delete(a.hash)
  history.pushState({from},'',a.hash)
  route()
  if(a.hasAttribute('data-search-jump'))main.querySelector('[name=q]')?.focus()
})
function update(){
  clearTimeout(pending)
  const q=main.querySelector('[name=q]').value.trim()
  params={...Object.fromEntries(new FormData(main.querySelector('.filters'))),q}
  history.replaceState({},'',catalog(params))
  main.querySelector('#heading').textContent=q?'Результаты поиска':'Каталог материалов'
  main.querySelector('#results').innerHTML=results(params)
}
main.addEventListener('submit',e=>{
  e.preventDefault()
  const form=e.target
  if(form.dataset.live==='true')return update()
  if(form.matches('.search'))location.hash=catalog({course:form.dataset.course,q:form.elements.q.value.trim()})
})
main.addEventListener('input',e=>{
  if(!e.target.matches('[data-live=true] input'))return
  clearTimeout(pending)
  pending=setTimeout(update,100)
})
main.addEventListener('change',e=>{
  const form=e.target.closest('.filters')
  if(!form)return
  if(e.target.name==='course'){
    const open=!form.querySelector('#extra').hidden
    form.innerHTML=controls({...Object.fromEntries(new FormData(form)),lesson:'',category:''},open)
    form.elements.course.focus()
  }
  update()
})
main.addEventListener('click',e=>{
  if(e.target.closest('[data-retry-lesson]')){
    const parts=(location.hash.split('?')[0]||'').slice(2).split('/')
    const id=parts[3]
    if(parts[0]==='course'&&parts[2]==='lesson'&&id){
      const lesson=db.lessonPages.find(row=>row.id===id||encodeURIComponent(row.id)===id)
      if(lesson)refreshLesson(lesson.id,location.hash,true)
    }
    return
  }
  if(e.target.closest('[data-retry-sheet]')){void syncSheet();return}
  const b=e.target.closest('#more')
  if(!b)return
  const region=main.querySelector('#extra')
  region.hidden=!region.hidden
  b.setAttribute('aria-expanded',String(!region.hidden))
})
window.addEventListener('popstate',route)
window.addEventListener('pagehide',()=>cleanup?.())
window.addEventListener('pageshow',e=>{if(e.persisted)route()})
async function syncSheet(){
  if(!await refreshSheet())return
  const h=location.hash
  if(h.startsWith('#/material/')){
    // A changed snapshot can add or remove a deep-linked resource. Do not interrupt
    // an open demo on refresh if its material is unchanged.
    if(shownMaterial!==JSON.stringify(detailItem(h)))route({preserve:true})
    return
  }
  if(h.startsWith('#/catalog')&&main.querySelector('#results')){
    main.querySelector('#results').innerHTML=results(params)
    const form=main.querySelector('.filters')
    if(!form.contains(document.activeElement))form.innerHTML=controls(params,!form.querySelector('#extra').hidden)
  }else if(!main.querySelector('input:focus')) route({preserve:true})
}
window.addEventListener('focus',()=>void syncSheet())
document.addEventListener('visibilitychange',()=>{if(!document.hidden)void syncSheet()})
load().then(async()=>{
  route()
  void syncSheet()
  setInterval(()=>{if(!document.hidden)void syncSheet()},60000)
}).catch(error=>{
  console.error(error)
  main.innerHTML='<h1>Не удалось открыть библиотеку</h1><p>Проверьте подключение и обновите страницу.</p>'
})


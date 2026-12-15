import {db,load,refreshSheet} from './model.js'
import {lessonPage} from './components/lesson.js'
import {copyExercise} from './components/lesson-pack.js'
import {home,course,listing,results,controls} from './components/browse.js'
import {detail,bindDetail} from './components/detail.js'
import {icon,catalog} from './components/ui.js'
const main=document.querySelector('main')
const nav=document.querySelector('#nav')
let cleanup,params={},pending,autorun
const scrolls=new Map()
history.scrollRestoration='manual'

function route({preserve=false}={}){
  const y=window.scrollY
  const expanded=preserve?main.querySelector('.practice-card[open]')?.dataset.practiceKey:null
  const restoreFocus=expanded!=null&&main.querySelector('.practice-card[open] summary')===document.activeElement
  cleanup?.()
  cleanup=null
  clearTimeout(pending)
  const hash=location.hash||'#/'
  const [path,query]=hash.slice(2).split('?')
  const [page,slug,id,lessonId]=path.split('/')
  const l=id==='lesson'&&db.lessons&&db.lessonPages.find(row=>encodeURIComponent(row.id)===lessonId||row.id===lessonId)
  const c=db.courses.find(x=>x.slug===slug)
  params=Object.fromEntries(new URLSearchParams(query))
  nav.innerHTML=`<a href="#/" ${!page?'aria-current="page"':''}>${icon('House')}Главная</a>
    <a href="#/catalog" ${page==='catalog'?'aria-current="page"':''}>${icon('LayoutGrid')}Каталог</a>`
  const m=page==='material'&&c&&db.items.find(row=>row.courseId===c.id&&row.slug===id)
  main.style.setProperty('--accent',c?.accent||'#376BA5')
  const back=(history.state?.from?.startsWith('#/catalog')&&history.state.from)||catalog({course:c?.id})
  if(!page)main.innerHTML=home()
  else if(page==='course'&&c&&l?.courseId===c.id)main.innerHTML=lessonPage(c,l,params.section)
  else if(page==='course'&&c&&!lessonId)main.innerHTML=course(c,id==='categories')
  else if(page==='catalog')main.innerHTML=listing(params)
  else if(m){
    main.innerHTML=detail(m,back)
    cleanup=bindDetail(m,autorun===hash)
  }else main.innerHTML='<h1>Страница не найдена</h1><a href="#/catalog">Открыть каталог</a>'
  autorun=null
  document.title=main.querySelector('h1').textContent+' · Магистр Кода'
  if(expanded!=null){
    const card=[...main.querySelectorAll('.practice-card')].find(item=>item.dataset.practiceKey===expanded)
    if(card){card.open=true;if(restoreFocus)card.querySelector('summary').focus({preventScroll:true})}
  }
  if(!preserve)main.focus({preventScroll:true})
  window.scrollTo(0,preserve?y:scrolls.get(hash)||0)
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
  const copy=e.target.closest('[data-copy-exercise]')
  if(copy){void copyExercise(copy);return}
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
  if(h.startsWith('#/material/'))return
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


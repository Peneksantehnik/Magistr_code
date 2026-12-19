const pixels=[
 '.....',
 '..##.',
 '.####',
 '..##.'
].join('')
const coords=i=>[1+Math.floor(i/5),1+i%5]
const selected=new Set([5,14])
const edge=8
const frames={full:[0,0,320,180],square:[70,0,180,180],vertical:[106,0,108,180]}
const frameNames={full:'Исходник',square:'Квадрат',vertical:'Вертикальный кадр'}

function pixelGrid(){
 return [...pixels].map((p,i)=>{
  const [r,c]=coords(i)
  return `<button class="pixel-cell" type="button" data-pixel="${i}" data-ink="${p==='#'?'leaf':'paper'}" aria-label="Ряд ${r}, клетка ${c}" aria-pressed="false"></button>`
 }).join('')
}

export function imageLab(id){
 if(id==='design-7205')return `<section class="panel block editor-lab" data-image-lab="mask">
  <h3>Спрячь фон, не стирая рисунок</h3>
  <div class="actions">
   <button class="btn" type="button" data-image-action="black" aria-pressed="true">Чёрная кисть</button>
   <button class="btn" type="button" data-image-action="white" aria-pressed="false">Белая кисть</button>
   <button class="btn" type="button" data-image-action="original" aria-pressed="false">Отключить маску</button>
   <button class="btn" type="button" data-image-action="background" aria-pressed="false">Тёмная подложка</button>
  </div>
  <div class="pixel-mask-grid" data-pixel-grid data-background="light" role="group" aria-label="Рисунок из четырёх рядов по пять клеток">${pixelGrid()}</div>
  <p role="status" data-image-result>Чёрная кисть скрывает пиксели слоя. Белая возвращает их.</p>
 </section>`
 if(id==='design-7208')return `<section class="panel block editor-lab" data-image-lab="crop">
  <h3>Два кадра из одного исходника</h3>
  <div class="actions">
   <button class="btn" type="button" data-frame="square" aria-pressed="false">Квадрат 1:1</button>
   <button class="btn" type="button" data-frame="vertical" aria-pressed="false">Вертикальный 3:5</button>
   <button class="btn" type="button" data-frame="full" aria-pressed="true">Вернуть края</button>
  </div>
  <svg class="crop-image-frame" viewBox="0 0 320 180" width="320" height="180" role="img" aria-label="В исходнике слева дерево, по центру лодка, справа знак." data-image-frame>
   <rect width="320" height="180" fill="#c6e7ff"/><circle cx="244" cy="33" r="20" fill="#ffd45c"/>
   <rect width="320" height="65" y="115" fill="#1e6e91"/>
   <path d="M37 114V78" stroke="#58442e" stroke-width="8"/><circle cx="37" cy="67" r="23" fill="#367648"/>
   <path d="M120 144h81l-14 16h-52Z" fill="#993b20"/><path d="M154 101v40h-31Z" fill="#ffffff"/>
   <path d="M280 115V77" stroke="#60442c" stroke-width="5"/><rect x="260" y="66" width="40" height="18" rx="4" fill="#c46c13"/>
  </svg>
  <p role="status" data-image-result>Исходник: видно дерево, лодку и знак. Пиксели ещё не скрыты.</p>
 </section>`
 return ''
}

export function bindImageLab(container){
 const lab=container.querySelector('[data-image-lab]')
 if(!lab)return
 const status=lab.querySelector('[data-image-result]')
 const mask=new Set()
 let brush='black', original=false, dark=false, edgeRestored=false
 const plot=lab.querySelector('[data-pixel-grid]')
 function redraw(){
  for(const button of plot.querySelectorAll('[data-pixel]')){
   const hide=!original&&mask.has(Number(button.dataset.pixel))
   button.dataset.hidden=String(hide)
   button.setAttribute('aria-pressed',String(hide))
  }
 }
 lab.addEventListener('click',event=>{
  const button=event.target.closest('button')
  if(!button)return
  const frame=button.dataset.frame
  if(frame&&Object.hasOwn(frames,frame)){
   const svg=lab.querySelector('[data-image-frame]')
   const dimensions=frames[frame]
   svg.setAttribute('viewBox',dimensions.join(' '))
   svg.setAttribute('width',dimensions[2])
   svg.setAttribute('aria-label',frame==='full'?'Видны дерево, лодка и знак.':'Кадр обрезан вокруг лодки.')
   for(const tab of lab.querySelectorAll('[data-frame]'))tab.setAttribute('aria-pressed',String(tab===button))
   status.textContent=frameNames[frame]+(frame==='full'?': оба края вернулись.':': края вне рамки скрыты, не удалены.')
   return
  }
  if(!plot)return
  const action=button.dataset.imageAction
  if(action==='black'||action==='white'){
   brush=action
   for(const tab of lab.querySelectorAll('[data-image-action=black],[data-image-action=white]'))tab.setAttribute('aria-pressed',String(tab===button))
   status.textContent=brush==='black'?'Чёрная кисть: скрывает выбранный пиксель.':'Белая кисть: восстанавливает выбранный пиксель.'
  }else if(action==='original'){
   original=!original
   button.setAttribute('aria-pressed',String(original))
   status.textContent=original?'Маска отключена. Все исходные пиксели на месте.':'Маска снова включена. Правки сохранены.'
   redraw()
  }else if(action==='background'){
   dark=!dark
   plot.dataset.background=dark?'dark':'light'
   button.setAttribute('aria-pressed',String(dark))
   status.textContent=dark?'Тёмная подложка показывает прозрачные места.':'Светлая подложка показывает прозрачные места.'
  }else if(button.dataset.pixel!==undefined){
   if(original){status.textContent='Чтобы редактировать, включи маску обратно.';return}
   const i=Number(button.dataset.pixel)
   if(brush==='black'){mask.add(i);if(i===edge)edgeRestored=false}
   else{if(i===edge&&mask.has(i))edgeRestored=true;mask.delete(i)}
   redraw()
   status.textContent=mask.size===2&&[...selected].every(n=>mask.has(n))&&edgeRestored
    ?'Готово: две фоновые клетки скрыты, контур восстановлен. Исходник не стёрт.'
    :`${brush==='black'?'Пиксель скрыт маской':'Пиксель виден'}. Всего скрыто: ${mask.size}.`
  }
 })
}

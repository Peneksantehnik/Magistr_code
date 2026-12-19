import {esc} from './ui.js'

const normalOrder=['Заголовок: Как встретить гостя','Проверь имя и отметь гостя','Покажи, где оставить вещи','Проводи в кабинет']
const badOrder=[normalOrder[2],'Декор: синяя плашка',normalOrder[0],normalOrder[1],normalOrder[3]]

export function designLab(id){
 if(id==='design-7204')return `<section class="panel block editor-lab" data-design-lab="trigger">
  <h3>Какой щелчок откроет ответ?</h3>
  <p>Проверь обе настройки: нажми фон, потом в другом прогоне кнопки Б и А. Отличается ли порядок ответов?</p>
  <div class="actions">
   <button type="button" class="btn" aria-pressed="true" data-mode="sequence">Ответы по очереди</button>
   <button type="button" class="btn" aria-pressed="false" data-mode="same-key">Каждой кнопке свой ответ</button>
  </div>
  <div class="actions">
   <button type="button" class="btn" data-click="background">Щёлкнуть по фону</button>
   <button type="button" class="btn" data-click="A">Нажать А</button>
   <button type="button" class="btn" data-click="B">Нажать Б</button>
   <button type="button" class="btn" data-reset>Начать заново</button>
  </div>
  <p role="status" data-design-result>Ни один ответ ещё не открыт.</p>
 </section>`
 if(id==='design-7305')return `<section class="panel block editor-lab" data-design-lab="reading">
   <h3>В каком порядке прозвучит инструкция?</h3>
   <p>На вид слайд в обоих вариантах одинаковый. Сравни порядок, в котором программа передаст информацию читателю.</p>
   <div class="panel"><h4>Как встретить гостя</h4>
    <ol><li>Проверь имя и отметь гостя</li><li>Покажи, где оставить вещи</li><li>Проводи в кабинет</li></ol>
   </div>
   <div class="actions">
    <button type="button" class="btn" aria-pressed="true" data-mode="visual">Вариант А</button>
    <button type="button" class="btn" aria-pressed="false" data-mode="logical">Вариант Б</button>
    <button type="button" class="btn primary" data-next>Следующий элемент</button>
   </div>
   <p role="status" data-design-result>Нажми «Следующий элемент», чтобы начать.</p>
   <details><summary>Как это применить к своему слайду</summary><p>${esc('Поставь заголовок перед инструкцией. Декоративное оформление не должно звучать как шаг действия. Эта модель показывает порядок, а не воспроизводит экранный диктор.')}</p></details>
 </section>`
 return ''
}

export function bindDesignLab(container){
 const lab=container.querySelector('[data-design-lab]')
 if(!lab)return
 const result=lab.querySelector('[data-design-result]')
 const trigger=lab.dataset.designLab==='trigger'
 let mode=trigger?'sequence':'visual'
 let active=[]
 let step=0
 function reset(){
  active=[]
  step=0
  result.textContent=trigger?'Ни один ответ ещё не открыт.':'Нажми «Следующий элемент», чтобы начать.'
 }
 lab.addEventListener('click',e=>{
  const button=e.target.closest('button')
  if(!button)return
  if(button.dataset.mode!==undefined){
   mode=button.dataset.mode
   for(const toggle of lab.querySelectorAll('[data-mode]'))toggle.setAttribute('aria-pressed',String(toggle===button))
   reset()
  }else if(button.hasAttribute('data-reset'))reset()
  else if(trigger&&button.dataset.click){
   const key=button.dataset.click
   const target=mode==='sequence'?['А','Б'][active.length]:key==='A'?'А':key==='B'?'Б':null
   if(target&&!active.includes(target))active.push(target)
   result.textContent=active.length?'Порядок открытия: '+active.join(', ')+'.':'Фон не открывает ответ.'
  }else if(!trigger&&button.hasAttribute('data-next')){
   const order=mode==='logical'?normalOrder:badOrder
   if(step===order.length){result.textContent='Инструкция закончилась.';return}
   result.textContent=(step+1)+' из '+order.length+': '+order[step]+'.'
   step++
  }
 })
}

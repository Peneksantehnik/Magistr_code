const views={
 welcome:['Афиша клуба','Клуб настольных игр · пятница, 15:00',[['form','Записаться']]],
 form:['Предпросмотр записи','Свободно 4 места. Для примера личные сведения не нужны.',[['confirm','Подтвердить'],['welcome','Назад']]],
 confirm:['Запись подтверждена','Это модель интерфейса. Ничего не отправлено.',[['welcome','Снова к афише']]]
}
const view=key=>{
  const [title,desc,buttons]=views[key]
  return `<h4 tabindex="-1">${title}</h4><p>${desc}</p><div class="actions">${buttons.map(([next,label])=>`<button type="button" class="btn" data-prototype-next="${next}">${label}</button>`).join('')}</div>`
}
export function prototypeLabMarkup(id){
  if(id!=='design-7301')return ''
  return `<section class="panel block editor-lab" data-prototype-lab>
    <h3>Проверь, куда ведут кнопки</h3>
    <div data-prototype-view>${view('welcome')}</div>
    <p role="status" data-prototype-status>Пройди с подтверждением и с возвратом. Сравни, что изменилось.</p>
  </section>`
}
export function bindPrototypeLab(container){
  const lab=container.querySelector('[data-prototype-lab]')
  if(!lab)return
  lab.addEventListener('click',e=>{
    const button=e.target.closest('[data-prototype-next]')
    if(!button||!Object.hasOwn(views,button.dataset.prototypeNext))return
    const stage=button.dataset.prototypeNext
    lab.querySelector('[data-prototype-view]').innerHTML=view(stage)
    lab.querySelector('[data-prototype-status]').textContent=stage==='confirm'?'Подтверждён только учебный маршрут.':stage==='welcome'?'Афиша. Новая запись не подтверждена.':'Выбери подтверждение или вернись без записи.'
    lab.querySelector('h4')?.focus()
  })
}

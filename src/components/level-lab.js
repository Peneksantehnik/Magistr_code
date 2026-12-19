export function levelLab(id){
  if(id==='unity-development-7101')return `<section class="panel block editor-lab" data-level-lab="path">
    <h3>Разложи сцену, чтобы путь был виден</h3>
    <p>Путь должен быть перед фоном, но не закрываться передним деревом. Меняй глубину и наблюдай, какой элемент перекрывает дорожку.</p>
    <div class="level-lab-path" data-path-scene data-depth="hidden">
      <span class="level-lab-back" aria-hidden="true">Фон · горы</span>
      <span class="level-lab-trail">Путь →</span>
      <span class="level-lab-tree">Дерево</span>
    </div>
    <div class="actions">
      <button type="button" class="btn" data-level-choice="hidden">Дерево перед дорогой</button>
      <button type="button" class="btn" data-level-choice="clear">Дерево за дорогой</button>
    </div>
    <p role="status" data-level-result>Дорожка частично закрыта.</p>
    <details><summary>Чем это похоже на сцену Unity?</summary><p>Sorting Layer и Order in Layer определяют порядок 2D-спрайтов. Цвет или глубина в браузере здесь только иллюстрируют перекрытие.</p></details>
  </section>`
  if(id==='unity-development-7103')return `<section class="panel block editor-lab" data-level-lab="turn">
    <h3>Успей подготовиться к повороту</h3>
    <p>Это пошаговая модель. Машина поворачивает через два шага после команды. Проверь, какая отметка даёт достаточно времени.</p>
    <div class="actions">
      <button type="button" class="btn" data-level-choice="early" aria-pressed="false">Ранняя подсказка</button>
      <button type="button" class="btn" data-level-choice="late" aria-pressed="false">Поздняя подсказка</button>
    </div>
    <p data-level-progress>Сначала выбери подсказку.</p>
    <div class="actions">
      <button type="button" class="btn" data-level-choice="steer" disabled>Начать поворот</button>
      <button type="button" class="btn" data-level-choice="step" disabled>Следующий участок</button>
    </div>
    <p role="status" data-level-result>Команда поворота ещё не подана.</p>
  </section>`
  return ''
}

export function bindLevelLab(container){
  const lab=container.querySelector('[data-level-lab]')
  if(!lab)return
  const result=lab.querySelector('[data-level-result]')
  let segment=0,sign=0,turnAt=null
  const control=key=>lab.querySelector('[data-level-choice="'+key+'"]')
  function status(){
    const visible=segment>=sign
    lab.querySelector('[data-level-progress]').textContent='Участок '+segment+' из 6. '+(visible?'Виден указатель →':'Указатель ещё не виден.')
    control('steer').disabled=!visible||turnAt!==null||segment>=6
    control('step').disabled=segment>=6
  }
  lab.addEventListener('click',e=>{
    const action=e.target.closest('[data-level-choice]')?.dataset.levelChoice
    if(!action)return
    if(lab.dataset.levelLab==='path'){
      lab.querySelector('[data-path-scene]').dataset.depth=action
      result.textContent=action==='clear'?'Путь читается целиком; дерево всё ещё перекрывает горы.':'Дерево перекрыло путь; можешь потерять направление.'
    }else if(action==='early'||action==='late'){
      segment=0
      sign=action==='early'?3:5
      turnAt=null
      control('early').setAttribute('aria-pressed',String(action==='early'))
      control('late').setAttribute('aria-pressed',String(action==='late'))
      result.textContent='Заезд начался.';status()
    }else if(action==='steer'){
      turnAt=segment+2
      result.textContent='Команда принята. Машина повернёт на участке '+turnAt+'.'; status()
    }else if(action==='step'){
      segment++
      if(segment===6)result.textContent=turnAt!==null&&turnAt<=6?'Поворот пройден.':'Команда пришла слишком поздно: выбран выход за трассу.'
      status()
    }
  })
}

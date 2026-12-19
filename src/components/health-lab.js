export const healthLabLessonId='unity-development-drive-1acn34n0h0q0Gq_Mrj-oHcYu0J1O4XfwE'

const maxHealth=3
const startingState=()=>({health:3,mode:'bug',found:false,wave:0,shield:false,terminal:false,won:false})
const rules={
  add:current=>current+1,
  max:current=>Math.max(maxHealth,current+1),
  min:current=>Math.min(maxHealth,current+1)
}

export function playHealthLab(state,action){
  const next={...state}
  const out=(message)=>({next,message})
  if(action==='reset')return {next:startingState(),message:'Станция готова. Найди ошибку в аптечке.'}
  if(action==='heal'&&state.mode==='bug'){
    next.health=rules.add(state.health)
    next.found=true
    return out('При полном здоровье аптечка дала лишнюю жизнь. Найди правило, которое не даст подняться выше 3.')
  }
  if(state.mode==='bug'&&state.found&&Object.hasOwn(rules,action)){
    // Check an injured player as well as a player at full health.
    const fromFull=rules[action](3), fromOne=rules[action](1)
    if(fromFull!==3||fromOne!==2)return out('Проверка: из 3 получилось '+fromFull+', из 1 получилось '+fromOne+'. Нужно 3 и 2. Попробуй другое правило.')
    Object.assign(next,startingState(),{mode:'test',health:2})
    return out('Правило работает. Теперь проверь его в игре: восстанови здоровье и переживи три волны.')
  }
  if(state.mode!=='test'||state.terminal||state.won)return out('Раунд завершён или ещё не начался.')
  if(action==='heal'){
    next.health=rules.min(state.health)
    return out(next.health===state.health?'Здоровье уже полное. Лишняя жизнь больше не начисляется.':'Аптечка восстановила одну жизнь.')
  }
  if(action==='shield'&&state.wave===0&&!state.shield){
    next.shield=true
    return out('Щит готов: следующая волна снимет щит, а не жизнь.')
  }
  if(action==='wave'){
    next.wave++
    if(state.shield)next.shield=false
    else next.health=Math.max(0,state.health-1)
    next.terminal=next.health===0
    next.won=next.wave===3&&!next.terminal
    const event=state.shield?'Щит поглотил удар.':'Враг появился и столкнулся с игроком: потеряна жизнь.'
    return out(next.terminal?event+' Жизней больше нет: игра окончена.':next.won?event+' Станция выстояла!':event)
  }
  return out('Продолжай раунд.')
}

export const healthLabMarkup=()=>`
<section class="health-lab panel" id="health-lab" data-health-lab aria-labelledby="health-lab-title">
  <header class="health-lab-head">
    <p class="library-kicker">Игровая лаборатория · 3–5 минут · без установки</p>
    <h2 id="health-lab-title">Сломанный аптечный пункт</h2>
    <p>Проверь аптечку, почини правило на C# и переживи три волны врагов. Это браузерная мини-игра: Unity для неё открывать не нужно.</p>
  </header>
  <div class="health-lab-board">
    <p class="health-lab-hud"><strong data-hp>Жизни: 3 из 3</strong> <span data-wave>Волны: 0 из 3</span> <span data-shield>Щит: нет</span></p>
    <div class="health-lab-meter" aria-hidden="true"><i></i><i></i><i></i></div>
    <p class="health-lab-status" role="status" data-feedback>Начни с аптечки, пока у героя полное здоровье.</p>
    <div class="health-lab-controls">
      <button type="button" class="btn" data-move="heal">Взять аптечку</button>
      <button type="button" class="btn" data-move="shield" hidden>Поднять щит</button>
      <button type="button" class="btn" data-move="wave" hidden>Запустить волну</button>
      <button type="button" class="btn" data-move="reset">Начать заново</button>
    </div>
    <div class="health-lab-rules" data-rules hidden>
      <h3>Как починить аптечку?</h3>
      <div class="health-lab-controls">
        <button type="button" class="btn" data-move="add"><code>health + 1</code></button>
        <button type="button" class="btn" data-move="max"><code>Mathf.Max(3, health + 1)</code></button>
        <button type="button" class="btn" data-move="min"><code>Mathf.Min(3, health + 1)</code></button>
      </div>
    </div>
  </div>
  <details class="health-lab-explain">
    <summary>Как перенести механику в Unity</summary>
    <p>В сцене урока спаун только создаёт врага. Жизнь снимает подтверждённое столкновение, а не само появление. Мини-игра для простоты объединяет эти события в один ход.</p>
    <pre tabindex="0"><code>// Фрагмент для существующего компонента жизней.
// health и maxHealth — поля этого компонента.
// Аптечка:
if (health &gt; 0)
    health = Mathf.Min(maxHealth, health + 1);

// Одно подтверждённое попадание:
if (health &lt;= 0) return;
if (hasShield)
{
    hasShield = false;
    return;
}
health--;
Debug.Log($"Жизни: {health}/{maxHealth}");
if (health == 0) Debug.Log("Игра окончена");</code></pre>
    <p>Перед переносом сверь имена полей и тип события в своей сцене. Проверь четыре случая: аптечка на максимуме; попадание со щитом; переход с 1 до 0; повторное попадание после 0 без второго сообщения. Если жизнь меняется дважды за одно столкновение, проверь, что урон не вызывается двумя обработчиками.</p>
  </details>
</section>`

export function bindHealthLab(board){
  if(!board||board.dataset.bound)return
  board.dataset.bound='1'
  let state=startingState()
  const at=selector=>board.querySelector(selector)
  const button=action=>at('[data-move="'+action+'"]')
  const cells=board.querySelectorAll('.health-lab-meter i')
  board.addEventListener('click',e=>{
    const action=e.target.closest('[data-move]')?.dataset.move
    if(!action)return
    const {next,message}=playHealthLab(state,action)
    const previous=state
    state=next
    at('[data-hp]').textContent='Жизни: '+state.health+' из 3'
    at('[data-shield]').textContent='Щит: '+(state.shield?'готов':'нет')
    at('[data-wave]').textContent='Волны: '+state.wave+' из 3'
    at('[data-feedback]').textContent=message
    board.classList.toggle('health-lab-overflow',state.health>3)
    cells.forEach((cell,i)=>cell.classList.toggle('spent',i>=state.health))
    at('[data-rules]').hidden=state.mode!=='bug'||!state.found
    const playable=!(state.won||state.terminal)
    button('heal').disabled=!playable
    button('wave').hidden=state.mode!=='test'
    button('wave').disabled=!playable
    button('shield').hidden=state.mode!=='test'
    button('shield').disabled=!playable||state.shield||state.wave>0
    if(action==='reset'||(previous.mode!==state.mode&&state.mode==='test'))button('heal').focus({preventScroll:true})
    if(!playable)button('reset').focus({preventScroll:true})
  })
}

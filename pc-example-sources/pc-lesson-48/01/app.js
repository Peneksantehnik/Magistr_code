const buttons = document.querySelectorAll('button[data-filter]');
const exhibits = document.querySelectorAll('#exhibits [data-category]');
const counter = document.querySelector('#count');

function showCategory(category) {
  let visible = 0;
  for (const exhibit of exhibits) {
    const matches = category === 'all' || exhibit.dataset.category === category;
    exhibit.hidden = !matches;
    if (matches) visible += 1;
  }
  for (const button of buttons) {
    button.setAttribute('aria-pressed', String(button.dataset.filter === category));
  }
  counter.textContent = `Экспонатов: ${visible}`;
}

for (const button of buttons) {
  button.addEventListener('click', () => showCategory(button.dataset.filter));
}

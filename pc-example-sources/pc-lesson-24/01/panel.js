const inputs = [...document.querySelectorAll("input[type=checkbox]")]
const result = document.querySelector("#result")

function update() {
    const [pass, pressure, emergency] = inputs.map(input => input.checked)
    const open = pass && pressure && !emergency
    result.dataset.open = String(open)
    result.textContent = open ? "Шлюз открыт" : "Шлюз закрыт"
}

inputs.forEach(input => input.addEventListener("change", update))
update()

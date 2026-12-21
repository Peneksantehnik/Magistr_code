#!/usr/bin/env bash
# Готовый учебный пример для Git Bash. Не передавайте путь для записи.
set -euo pipefail
set -o noclobber
umask 077
if (( $# != 0 )); then
  printf '%s\n' 'Путь передавать нельзя: скрипт создаёт только свою новую временную папку.' >&2
  exit 2
fi
if ! command -v git >/dev/null || ! command -v mktemp >/dev/null; then
  printf '%s\n' 'Откройте Git Bash (нужен Git 2.28 или новее).' >&2
  exit 1
fi
# Изолировать действия от настроек и репозиториев, с которыми запущена оболочка.
for key in ${!GIT_@}; do unset "$key"; done
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_SYSTEM=/dev/null GIT_CONFIG_GLOBAL=/dev/null
export GIT_TERMINAL_PROMPT=0 GIT_PAGER=cat GIT_EDITOR=:
lab=$(mktemp -d -- /tmp/magistr-git-lab.XXXXXXXX)
cd -P -- "$lab"
shopt -s dotglob nullglob
entries=(*)
if (( ${#entries[@]} != 0 )); then
  printf '%s\n' 'Временная папка не пуста. Не записываю файлы.' >&2
  exit 1
fi
printf 'Учебная папка: %s\n' "$PWD"
git init -q -b main --template=
git config --local core.hooksPath /dev/null
git config --local user.name 'Учебная редакция'
git config --local user.email student@example.invalid
printf 'Афиша школьного показа\n' > plan.txt
printf '*.tmp\n' > .gitignore
printf 'Черновая заметка\n' > notes.tmp
git add plan.txt .gitignore
git commit -qm 'Начать афишу'
git switch -qc details
printf 'Начало в 18:00\n' > schedule.txt
git add schedule.txt
git commit -qm 'Записать расписание'
git switch -q main
printf 'Вход с 17:45\n' > entrance.txt
git add entrance.txt
git commit -qm 'Уточнить правила входа'
git merge --no-edit details
git tag -a v1 -m 'Согласованная афиша'
# Изменяется только файл, который создал этот же скрипт в своей новой папке.
printf 'Начало в 20:00\n' >| schedule.txt
git add schedule.txt
git commit -qm 'Предложить другой час'
git revert --no-edit HEAD
git log --oneline --graph --decorate --all
git diff --exit-code v1 HEAD -- schedule.txt
git check-ignore notes.tmp
test -z "$(git status --porcelain --untracked-files=all)"
cat schedule.txt entrance.txt
printf 'Готово: рабочая папка чистая. Для повторного просмотра: git -C %q log --oneline --graph --decorate --all\n' "$PWD"

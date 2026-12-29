# Спільне для всіх демонстрацій. Усе відбувається в тимчасовій теці, ваші сховища й налаштування не зачеплено.
export LC_ALL=C.UTF-8 LANGUAGE=en GIT_PAGER=cat GIT_CONFIG_NOSYSTEM=1 GIT_TERMINAL_PROMPT=0
BOX="${TMPDIR:-/tmp}/tspp-lecture10"
export GIT_CONFIG_GLOBAL="$BOX/config"
T=0
start() {                                  # порожня пісочниця
  rm -rf "$BOX"; mkdir -p "$BOX/shop"; cd "$BOX/shop" || exit 1; T=0
  cat > "$BOX/config" <<'CFG'
[init]
	defaultBranch = main
[user]
	name = Олена Гнатюк
	email = olena@example.com
[core]
	autocrlf = false
	quotepath = false
	abbrev = 7
	editor = true
[advice]
	detachedHead = false
[color]
	ui = false
CFG
}
say()  { printf '\n\033[33m%s\033[0m\n' "$*"; }            # пояснення
r()    { printf '\033[36m$ %s\033[0m\n' "$*"; eval "$*"; }  # показати команду й виконати
tick() { T=$((T+1)); export GIT_AUTHOR_DATE="2026-11-02T10:$(printf %02d $((T%60))):00+02:00" GIT_COMMITTER_DATE="2026-11-02T10:$(printf %02d $((T%60))):00+02:00"; }
save() { tick; git add -A; git commit -q -m "$1"; }         # тихий коміт
graph(){ r "git log --oneline --graph --all"; }

#!/usr/bin/env bash
# Claude Code 사용자 환경 양방향 동기화.
# 하네스 레포의 받기 전용 clone(~/.config/claude-harness/machine.json의 syncCheckout)에서만 돈다.
#   ./sync.sh          이 맥 → 레포(export) → 변경 없으면 pull → 레포 → 이 맥(import)
#                      변경이 원격 main과 모두 똑같으면 되돌리고 이어서 받는다. 하나라도 다르면 그대로 두고 멈춘다
#                      예외: 남은 변경이 지난 export가 만든 그대로면 멈추지 않고 다시 export 한다
#   ./sync.sh --first  새 맥 첫 설치. export 를 건너뛰고 받기만 한다
#   ./sync.sh --yes    실행되는 설정 변경 확인(y/N)을 묻지 않고 적용한다. 자동 실행(launchd/sync-auto.sh)용
# 레포에 넣는 범위·이유는 README.md 참고.
set -euo pipefail

REPO="$(cd "$(dirname "$0")" && pwd)"
FIRST=0
YES=0
for arg in "$@"; do
  case "$arg" in
    --first) FIRST=1 ;;
    --yes) YES=1 ;;
    *) echo "✋ 모르는 인자: $arg (쓸 수 있는 것: --first · --yes)" >&2; exit 2 ;;
  esac
done

die() { echo "✋ $*" >&2; exit 1; }

# ── 0. 자리 확인 ─────────────────────────────────────────────
# 받기 전용 clone(이 맥 machine.json의 syncCheckout)의 깨끗한 main에서만 돈다. 개발 checkout에서 돌면
# 작업 중인 브랜치 · 안 올린 변경 위에서 export · pull 한다(ADR-071 결정 2). 경로는 계약(paths.py)에서 읽는다(결정 3).
TOP="$(git -C "$REPO" rev-parse --show-toplevel 2>/dev/null)" || die "git 레포가 아닙니다: $REPO. 하네스 레포의 dotfiles/sync.sh로만 돕니다"
PATHS="$TOP/plugins/claude-harness/hooks/lib/paths.py"
[ -f "$PATHS" ] || die "하네스 레포의 dotfiles/sync.sh로만 돕니다(없음: $PATHS)"
DIRTY_STOP="받기 clone에 안 올린 변경이 있어 멈췄습니다. commit·push 하거나 되돌린 뒤 다시 실행하세요: $TOP"   # 앞부분을 sync-auto.sh가 읽는다
on_main() {
  local branch
  branch="$(git -C "$TOP" symbolic-ref --short -q HEAD || echo '(분리된 HEAD)')"
  [ "$branch" = main ] || die "받기 clone이 main이 아니라($branch) 멈췄습니다: $TOP"
}
clean_main() {   # 받기 clone이 main이고 레포 어디에도 안 올린 변경이 없어야 한다. 멈추기만 한다(되돌리지 않는다)
  local dirty
  on_main
  dirty="$(git -C "$TOP" status --porcelain)" || die "git status 실패: $TOP"
  [ -z "$dirty" ] || { printf '%s\n' "$dirty" | head -20; die "$DIRTY_STOP"; }
}
SC="$(python3 "$PATHS" machine syncCheckout)" || die "경로 계약을 읽지 못했습니다(위 줄 참고)"
if [ -z "$SC" ]; then
  [ $FIRST -eq 1 ] || die "이 맥에 받기 clone이 정해지지 않았습니다. 받기 clone에서 dotfiles/sync.sh --first 를 돌리세요"
  clean_main   # 적기 전에 본다. 개발 checkout에서 잘못 불러도 machine.json이 남지 않게
  mdir="$(python3 "$PATHS" get local.dir)" && mname="$(python3 "$PATHS" get local.machine)" || die "경로 계약에서 machine.json 자리를 읽지 못했습니다"
  # 이미 있는 파일이면 다른 값(vault 등)은 지키고 syncCheckout만 채운다. 깨진 파일은 덮지 않고 멈춘다
  python3 -I - "$mdir/$mname" "$TOP" <<'PY' || die "machine.json 을 쓰지 못했습니다: $mdir/$mname"
import json, os, sys
path, top = os.path.expanduser(sys.argv[1]), sys.argv[2]
home = os.path.realpath(os.path.expanduser("~"))
real = os.path.realpath(top)
data = {"version": 1, "syncCheckout": "", "vault": ""}
if os.path.lexists(path):
    try:
        with open(path, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"{path} 를 읽지 못했습니다({e}). 고치거나 지운 뒤 다시 실행하세요")
    if not isinstance(old, dict):
        sys.exit(f"{path} 가 JSON 객체가 아닙니다. 고치거나 지운 뒤 다시 실행하세요")
    data.update(old)
data["syncCheckout"] = "~/" + os.path.relpath(real, home) if real.startswith(home + os.sep) else real
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w", encoding="utf-8") as f:
    f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
print(f"ℹ️  받기 clone을 적었습니다: {path} (syncCheckout = {data['syncCheckout']})")
PY
  SC="$TOP"
fi
[ "$(cd "$SC" 2>/dev/null && pwd -P)" = "$(cd "$TOP" && pwd -P)" ] || die "받기 clone은 $SC 입니다. 거기서 dotfiles/sync.sh를 돌리세요(지금: $TOP)"
on_main   # 안 올린 변경은 잠금을 잡은 뒤에 본다

# 같은 레포에서 둘이 겹쳐 돌면 export · .pending 을 서로 덮는다. 먼저 잡은 쪽만 돈다.
# 잠금은 폴더(mkdir은 원자적) + 잡은 pid. 바쁘면 종료 75(성공 0과 구별해 자동 받기가 「받기 끝」으로 적지 않게).
# 남은 잠금(SIGKILL · 전원 차단)은 넘겨받는다: pid가 sync.sh가 아니거나(죽음 · 재부팅 뒤 재사용) pid 없이 1분이 지났을 때.
# 남은 잠금을 둘이 같은 순간 넘겨받으면 둘 다 돌 수 있다(드묾, 받아들임).
LOCK="$REPO/.sync.lock"
take_lock() { mkdir "$LOCK" 2>/dev/null && echo $$ > "$LOCK/pid"; }
busy() { echo "ℹ️  다른 sync.sh가 돌고 있어 끝냅니다${1-}"; exit 75; }
if ! take_lock; then
  holder="$(cat "$LOCK/pid" 2>/dev/null || true)"
  if [ -z "$holder" ]; then
    [ -n "$(find "$LOCK" -maxdepth 0 -mmin +1 2>/dev/null)" ] || busy   # 막 잡혀 pid를 쓰기 전일 수 있다
  elif ps -p "$holder" -o command= 2>/dev/null | grep -q 'sync\.sh'; then
    busy "(pid $holder)"
  fi
  rm -rf "$LOCK"
  take_lock || busy
fi
EXPORTING=0   # export가 파일을 쓰는 동안만 1. 도중에 죽어도 남은 변경을 다음 실행이 알아보게 끝날 때 적는다(note_export)
trap '[ "$EXPORTING" = 1 ] && note_export; [ "$(cat "$LOCK/pid" 2>/dev/null)" = "$$" ] && rm -rf "$LOCK"' EXIT   # 내 잠금만 푼다

# ── 안 올린 변경이 원격 main과 똑같으면 되돌린다 ─────────────────
# 승인된 설정을 이 맥에 먼저 깔면 export가 원격 main과 같은 변경을 만들어 받기가 멈춘다. 그 변경만 푼다(ADR-081 PR 2).
# 하나라도 다르거나 확인이 하나라도 실패하면 아무것도 바꾸지 않는다. 같은 것만 골라 되돌리지도 않는다.
# if · || 에 걸어 부르면 set -e가 꺼지므로 줄마다 실패를 직접 돌려준다.
TARGET=""   # 견준 원격 main의 커밋. 4절은 이 커밋을 그대로 받는다
WHY=""      # 되돌리지 않은 까닭 한 줄
show_paths() {   # show_paths <경로>...  — 20줄까지. 이름 속 제어 문자는 ?로 바꾼다
  local p n=0
  for p in "$@"; do
    [ $n -lt 20 ] || { echo "  … 그 밖에 $(($# - 20))개"; return 0; }
    printf '  %s\n' "${p//[[:cntrl:]]/?}"
    n=$((n + 1))
  done
}
drop_if_same() {   # 0 = 모두 같아 되돌림 · 1 = 되돌리지 않음(WHY) · 되돌리다 실패하면 die
  local tmp rc=0
  WHY="견줄 임시 폴더를 만들지 못함"
  tmp="$(mktemp -d)" && [ -n "$tmp" ] || return 1
  compare_and_drop "$tmp" || rc=$?
  rm -rf "$tmp"
  [ $rc -ne 2 ] || die "원격 main과 똑같은 변경을 되돌리다 멈췄습니다($WHY). git status로 확인하세요: $TOP"
  return $rc
}
compare_and_drop() {   # compare_and_drop <임시 폴더>  — 0 되돌림 · 1 아무것도 안 바꿈 · 2 되돌리다 실패
  local tmp="$1" p left
  local all=() added=() rest=()
  if [ -z "$TARGET" ]; then
    WHY="원격을 받지 못함"
    git -C "$TOP" fetch --quiet origin main || return 1
    TARGET="$(git -C "$TOP" rev-parse --verify --quiet 'refs/remotes/origin/main^{commit}')" || { TARGET=""; return 1; }
    [ -n "$TARGET" ] || return 1
  fi
  WHY="이 맥의 main이 원격 main보다 뒤에 있지 않음"
  git -C "$TOP" merge-base --is-ancestor HEAD "$TARGET" || return 1
  WHY="스테이징된 변경이 있음"
  git -C "$TOP" diff --cached --quiet || return 1
  left="$(git -C "$TOP" diff --no-renames --name-only --diff-filter=A)" || return 1   # git add -N 은 위 줄에 안 잡힌다
  [ -z "$left" ] || return 1

  WHY="바뀐 파일을 읽지 못함"
  GIT_INDEX_FILE="$tmp/index" git -C "$TOP" read-tree HEAD || return 1
  GIT_INDEX_FILE="$tmp/index" git -C "$TOP" add -A || return 1
  GIT_INDEX_FILE="$tmp/index" git -C "$TOP" diff-index --cached --no-renames --name-only -z HEAD > "$tmp/all" || return 1
  GIT_INDEX_FILE="$tmp/index" git -C "$TOP" diff-index --cached --no-renames --name-only -z --diff-filter=A HEAD > "$tmp/added" || return 1
  GIT_INDEX_FILE="$tmp/index" git -C "$TOP" diff-index --cached --no-renames --name-only -z --diff-filter=a HEAD > "$tmp/rest" || return 1
  while IFS= read -r -d '' p; do all+=("$p"); done < "$tmp/all" || return 1
  while IFS= read -r -d '' p; do added+=("$p"); done < "$tmp/added" || return 1
  while IFS= read -r -d '' p; do rest+=("$p"); done < "$tmp/rest" || return 1
  [ ${#all[@]} -gt 0 ] && [ $((${#added[@]} + ${#rest[@]})) -eq ${#all[@]} ] || return 1
  # 이 둘을 되돌리면 가려졌던 파일이 드러나거나 다른 파일이 바뀐 것으로 보여, 되돌린 뒤에야 멈추게 된다
  for p in "${all[@]}"; do
    case "${p##*/}" in
      .gitignore|.gitattributes) WHY="무시 규칙 파일이 바뀜: ${p//[[:cntrl:]]/?}"; return 1 ;;
    esac
  done

  WHY="원격 main과 견주지 못함"
  if ! GIT_LITERAL_PATHSPECS=1 GIT_INDEX_FILE="$tmp/index" git -C "$TOP" diff-index --cached --quiet "$TARGET" -- "${all[@]}"; then
    # 견주기 자체가 실패했으면 목록도 비거나 실패한다. 그때는 위 까닭을 그대로 둔다
    GIT_LITERAL_PATHSPECS=1 GIT_INDEX_FILE="$tmp/index" git -C "$TOP" diff-index --cached --no-renames --name-only -z "$TARGET" -- "${all[@]}" > "$tmp/diff" || return 1
    IFS= read -r -d '' p < "$tmp/diff" || return 1
    WHY="원격 main과 다른 파일: ${p//[[:cntrl:]]/?}"
    return 1
  fi
  # 지우고 되돌릴 자리가 파일(또는 링크)인지 먼저 다 본다. 폴더면 안의 무시되는 파일까지 사라질 수 있다
  if [ ${#added[@]} -gt 0 ]; then
    for p in "${added[@]}"; do
      WHY="파일이 아닌 새 항목: ${p//[[:cntrl:]]/?}"
      [ -L "$TOP/$p" ] || [ -f "$TOP/$p" ] || return 1
    done
  fi
  if [ ${#rest[@]} -gt 0 ]; then
    for p in "${rest[@]}"; do
      WHY="파일 자리에 폴더가 있음: ${p//[[:cntrl:]]/?}"
      [ -L "$TOP/$p" ] || [ ! -d "$TOP/$p" ] || return 1
    done
  fi

  # 여기부터 바꾼다
  if [ ${#added[@]} -gt 0 ]; then
    for p in "${added[@]}"; do
      WHY="지우지 못함: ${p//[[:cntrl:]]/?}"
      rm -f "$TOP/$p" || return 2
    done
  fi
  if [ ${#rest[@]} -gt 0 ]; then
    WHY="git checkout 실패"
    GIT_LITERAL_PATHSPECS=1 git -C "$TOP" checkout --quiet HEAD -- "${rest[@]}" || return 2
  fi
  WHY="되돌린 뒤에도 변경이 남음"
  left="$(git -C "$TOP" status --porcelain)" || return 2
  [ -z "$left" ] || return 2
  WHY=""
  echo "ℹ️  안 올린 변경 ${#all[@]}개가 원격 main과 똑같아 되돌리고 이어서 받습니다"
  show_paths "${all[@]}"
}

# ── 지난 export가 남긴 변경은 다시 export 해서 푼다 ───────────────
# export가 멈추면(변경 검사 · 비밀값 검사) 쓴 파일이 받기 clone에 남는다. 그 뒤 이 맥의 값이 원래대로 돌아와도
# 시작 검사가 남은 변경에 걸려 export까지 못 가고 주기마다 멈춘다. export 직후의 작업 트리를 tree 해시 하나로 적어 두고,
# 시작할 때 해시가 그대로면(그 뒤 아무도 안 고쳤으면) export로 넘어간다. export가 그 파일들을 이 맥의 값으로 다시 쓴다.
# 한 글자라도 다르거나, 해시를 못 뜨거나, 적어 둔 것을 못 읽으면 지금처럼 멈춘다. 아무것도 지우지 않는다.
LEFT="$REPO/.export-left"   # .gitignore(허용 목록)가 무시한다
tree_hash() {   # 작업 트리 전체(무시되는 파일 제외)의 tree 해시를 낸다. 못 뜨면 실패
  local tmp h rc=0
  tmp="$(mktemp -d)" && [ -n "$tmp" ] || return 1
  h="$(GIT_INDEX_FILE="$tmp/index" git -C "$TOP" read-tree HEAD \
    && GIT_INDEX_FILE="$tmp/index" git -C "$TOP" add -A \
    && GIT_INDEX_FILE="$tmp/index" git -C "$TOP" write-tree)" || rc=1
  rm -rf "$tmp"
  [ $rc -eq 0 ] && printf '%s' "$h" | grep -qE '^[0-9a-f]{40,64}$' || return 1
  printf '%s\n' "$h"
}
left_by_export() {   # 0 = 남은 변경이 지난 export 직후 그대로다
  local want now
  [ $FIRST -eq 0 ] || return 1   # --first는 export를 안 돌려 남은 변경을 못 덮는다
  [ -f "$LEFT" ] && [ ! -L "$LEFT" ] || return 1
  want="$(cat "$LEFT" 2>/dev/null)" || return 1
  printf '%s' "$want" | grep -qE '^[0-9a-f]{40,64}$' || return 1
  now="$(tree_hash)" || return 1
  [ "$now" = "$want" ]
}
note_export() {   # export 직후에 부른다. 변경이 있으면 그 상태의 해시를 적고, 없거나 못 뜨면 기록을 지운다
  local h
  rm -f "$LEFT"
  [ -n "$(git -C "$TOP" status --porcelain)" ] || return 0
  h="$(tree_hash)" || return 0
  printf '%s\n' "$h" > "$LEFT"
}

# 시작 검사. 잠금을 잡은 뒤, export가 레포를 덮기 전에 본다. 다른 sync.sh가 export 하는 도중의 변경을 되돌리지 않게
dirty="$(git -C "$TOP" status --porcelain)" || die "git status 실패: $TOP"
if [ -n "$dirty" ] && ! drop_if_same; then
  if left_by_export; then
    echo "ℹ️  남은 변경이 지난 export가 만든 그대로라 다시 export 하고 이어 갑니다"
  else
    printf '%s\n' "$dirty" | head -20
    echo "  까닭: $WHY"
    die "$DIRTY_STOP"
  fi
fi

C="$HOME/.claude"
A="$HOME/.agents"
CCS="$HOME/.config/ccstatusline"
STATUS_SCRIPTS="statusline-5hr-segment.sh statusline-skill-hints.sh statusline-sdd.py statusline-session-name.sh"   # ccstatusline custom-command 가 부르는 스크립트
EXTRA_FILES="bin/daily-hub daily-hub.json hooks/korean-reply.py"   # 하루 마감 페이지 래퍼·설정(claude-harness scripts/daily-hub) · settings.json 이 부르는 훅
MY_SKILL_SKIP="synced aside-browser herdr"   # 계정 동기화 · Aside 앱 관리 · 설치된 herdr가 정본(받기 단계가 만든다) → 옮기지 않음
# herdr · Ghostty 설정 · 상태판(seat.py) · 셸 alias. 레포 → ~/.config 받기만 한다(레포가 정본, export하지 않는다).
# ~/.config/herdr 에는 소켓 · 로그 · 세션 파일이 있어 폴더를 통째로 지우거나 덮지 않고 이 파일들만 쓴다.
CONFIG_FILES="herdr/config.toml herdr/seat/seat.py ghostty/config.ghostty zsh/aliases.zsh"

# 두 스킬 폴더가 서로 다른 실폴더이고 내용이 같으면 0. 다르거나 못 읽으면 1.
# 한계: 실행 권한만 다른 것은 같다고 본다(diff는 권한을 안 본다).
same_skill() {   # same_skill <폴더 a> <폴더 b>
  [ -d "$1" ] && [ -d "$2" ] && [ ! -L "$1" ] && [ ! -L "$2" ] || return 1
  [ ! "$1" -ef "$2" ] || return 1
  diff -rq -x .DS_Store "$1" "$2" >/dev/null 2>&1 || return 1
}

# herdr 스킬은 설치된 herdr의 `herdr --skill` 출력으로 만든다(herdr를 올려도 스킬이 낡지 않게).
# 출력이 이상하면 기존 파일을 지킨다. $C만 쓴다(테스트가 이 함수만 떼어 C=<임시>로 돈다).
# >>> herdr-skill
herdr_skill() {
  if ! command -v herdr >/dev/null 2>&1; then
    echo "ℹ️ herdr가 없어 herdr 스킬을 건너뛴다"
    return 0
  fi
  local out
  if out="$(herdr --skill 2>/dev/null)" && [ "${out:0:3}" = "---" ]; then
    mkdir -p "$C/skills/herdr"
    printf '%s\n' "$out" > "$C/skills/herdr/SKILL.md"
  else
    echo "⚠️ herdr --skill 출력이 이상해 herdr 스킬을 그대로 둔다"
  fi
}
# <<< herdr-skill

# ~/.zshrc 에 alias 파일을 부르는 줄이 없으면 받기 때 이 줄을 한 번만 끝에 더한다(있으면 건드리지 않는다).
# 테스트(tests/test_sync_zshrc.py)가 이 블록만 떼어 HOME=<임시>로 돈다.
# >>> zshrc-alias
ZSHRC="$HOME/.zshrc"
ALIAS_SRC='[ -f "$HOME/.config/zsh/aliases.zsh" ] && source "$HOME/.config/zsh/aliases.zsh"'
zshrc_has_alias() { grep -qsF ".config/zsh/aliases.zsh" "$ZSHRC"; }
zshrc_add_alias() { zshrc_has_alias || printf '\n%s\n' "$ALIAS_SRC" >> "$ZSHRC"; }
# <<< zshrc-alias

# ── 1. 도구 확인 ─────────────────────────────────────────────
missing=()
for t in git python3 jq bun ccstatusline claude; do
  command -v "$t" >/dev/null 2>&1 || missing+=("$t")
done
if [ ${#missing[@]} -gt 0 ]; then
  echo "  brew install jq oven-sh/bun/bun"
  echo "  bun add -g ccstatusline@2.2.19"
  echo "  Claude Code: https://code.claude.com/docs/en/setup"
  die "필요한 도구가 없습니다: ${missing[*]}"
fi

# settings.json 처리는 python 한 곳에서 한다. 모드: export | import
settings_py() {
  python3 -I - "$@" <<'PY'
import json, os, sys, re

mode, repo = sys.argv[1], sys.argv[2]
home = os.environ["HOME"]
C = os.path.join(home, ".claude")
CCS = os.path.join(home, ".config", "ccstatusline", "settings.json")
CJ = os.path.join(home, ".claude.json")

# 레포에 넣는 settings.json 키 (허용 목록). 이 밖의 키는 각 맥에 그대로 남는다
# model(기본 모델)은 맥마다 따로 둔다. 넣으면 한 맥에서 모델만 바꿔도 export가 변경을 만들어 받기가 멈춘다
KEEP = ["effortLevel", "modelSettings", "tui", "statusLine", "hooks",
        "enabledPlugins", "extraKnownMarketplaces", "permissions",
        "includeCoAuthoredBy", "inputNeededNotifEnabled", "agentPushNotifEnabled", "outputStyle",
        "cleanupPeriodDays"]
SENSITIVE = ["hooks", "permissions", "enabledPlugins", "extraKnownMarketplaces"]

def load(p, default=None):
    try:
        with open(p) as f:
            return json.load(f)
    except FileNotFoundError:
        return default

def dump(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n")

def walk(obj, fn):
    if isinstance(obj, dict):
        return {k: walk(v, fn) for k, v in obj.items()}
    if isinstance(obj, list):
        return [walk(v, fn) for v in obj]
    return fn(obj) if isinstance(obj, str) else obj

home_re = re.compile(re.escape(home) + r"(?=/|$)")
to_ph = lambda o: walk(o, lambda s: home_re.sub("__HOME__", s))
from_ph = lambda o: walk(o, lambda s: s.replace("__HOME__", home))

def prune_hooks(hooks):
    """빈 묶음·이벤트를 지운 hooks 를 돌려준다"""
    out = {}
    for ev, groups in (hooks or {}).items():
        for g in groups:
            if g.get("hooks"):
                out.setdefault(ev, []).append(g)
    return out

if mode == "export":
    s = load(os.path.join(C, "settings.json"), {})
    out = {k: s[k] for k in KEEP if k in s}
    if "hooks" in out:
        out["hooks"] = prune_hooks(out["hooks"])
    dump(os.path.join(repo, "claude/settings.json"), to_ph(out))
    if os.path.exists(CCS):
        dump(os.path.join(repo, "ccstatusline/settings.json"), to_ph(load(CCS)))
    MCP_LOCAL_ONLY = {"idea"}   # 이 맥의 IDE 전용 로컬 주소라 옮기지 않는다
    mcp = {k: v for k, v in ((load(CJ, {}) or {}).get("mcpServers", {})).items() if k not in MCP_LOCAL_ONLY}
    dump(os.path.join(repo, "claude/mcp-servers.json"), to_ph(mcp))

elif mode == "import":
    # 결과를 .pending/ 에 쓰고, 민감 키가 바뀌었으면 그 목록을 남긴다. 적용은 bash 가 확인 뒤 한다
    pend = os.path.join(repo, ".pending")
    os.makedirs(pend, exist_ok=True)
    r = from_ph(load(os.path.join(repo, "claude/settings.json"), {}))
    local = load(os.path.join(C, "settings.json"), {}) or {}
    l_mine = prune_hooks(local.get("hooks"))
    changed = []
    for k in SENSITIVE:
        before = l_mine if k == "hooks" else local.get(k)
        if (before or None) != (r.get(k) or None):
            changed.append(k)
            print(f"── {k} 변경 ──")
            print("  지금:", json.dumps(before, ensure_ascii=False, sort_keys=True)[:1500])
            print("  레포:", json.dumps(r.get(k), ensure_ascii=False, sort_keys=True)[:1500])
    new = dict(local)
    for k in KEEP:
        if k in r:
            new[k] = r[k]
    with open(os.path.join(pend, "settings.json"), "w") as f:
        f.write(json.dumps(new, indent=2, ensure_ascii=False) + "\n")

    rc = os.path.join(repo, "ccstatusline/settings.json")
    if os.path.exists(rc):
        rcs = from_ph(load(rc))
        if load(CCS) != rcs:
            changed.append("ccstatusline")
            print("── ccstatusline 위젯 변경 ──")
        dump(os.path.join(pend, "ccstatusline.json"), rcs)

    # MCP: 이 맥에 없는 서버만 등록 대상. 이미 있는데 다르면 알리기만 한다
    rm = from_ph(load(os.path.join(repo, "claude/mcp-servers.json"), {}))
    lm = (load(CJ, {}) or {}).get("mcpServers", {})
    with open(os.path.join(pend, "mcp-add.tsv"), "w") as f:
        for name, cfg in rm.items():
            if name not in lm:
                changed.append("mcp:" + name)
                print(f"── MCP 서버 추가: {name} ──\n  ", json.dumps(cfg, ensure_ascii=False))
                f.write(name + "\t" + json.dumps(cfg, ensure_ascii=False) + "\n")
            elif lm[name] != cfg:
                print(f"⚠️  MCP {name} 설정이 레포와 다릅니다. 손으로 확인하세요(자동 변경 안 함)")
    with open(os.path.join(pend, "changed"), "w") as f:
        f.write("".join(c + "\n" for c in changed))
PY
}

# ── 2. export ───────────────────────────────────────────────
if [ $FIRST -eq 0 ]; then
  EXPORTING=1
  settings_py export "$REPO"
  cp "$C/CLAUDE.md" "$REPO/claude/CLAUDE.md"
  for s in $STATUS_SCRIPTS; do cp "$C/$s" "$REPO/claude/$s"; done
  rm -rf "$REPO/claude/output-styles"
  [ -d "$C/output-styles" ] && cp -R "$C/output-styles" "$REPO/claude/output-styles"
  for x in $EXTRA_FILES; do [ -f "$C/$x" ] && mkdir -p "$(dirname "$REPO/claude/$x")" && cp "$C/$x" "$REPO/claude/$x"; done
  rm -rf "$REPO/claude/skills" && mkdir -p "$REPO/claude/skills"
  for d in "$C"/skills/*/; do
    n="$(basename "$d")"
    [ -L "${d%/}" ] && continue                         # npx skills 링크는 agents/ 쪽으로
    case " $MY_SKILL_SKIP " in *" $n "*) continue ;; esac
    if same_skill "${d%/}" "$A/skills/$n"; then continue; fi   # 아직 링크로 안 바뀐 사본. 레포에 다시 들어가면 자동 받기가 멈춘다. agents/ 쪽이 옮긴다
    cp -R "${d%/}" "$REPO/claude/skills/$n"
  done
  rm -rf "$REPO/agents" && mkdir -p "$REPO/agents"
  cp -R "$A/skills" "$REPO/agents/skills"
  [ -f "$A/.skill-lock.json" ] && cp "$A/.skill-lock.json" "$REPO/agents/skill-lock.json"
  find "$REPO" -name .DS_Store -not -path "*/.git/*" -delete
  note_export   # 아래 검사에서 멈춰도 남은 변경을 다음 실행이 알아보게, 검사 앞에서 적는다
  EXPORTING=0
  # >>> secret-scan: 비밀값·회사 식별자 검사(실제 키 모양만). 회사 식별자는 공개 레포라 여기 적지 않고 레포 밖 목록(한 줄에 정규식 하나)에서 읽는다. tests/test_sync_scan.py가 이 줄부터 <<< 표시까지 떼어 돈다
  pat='sk-ant-|ghp_|github_pat_|gho_|AKIA[0-9A-Z]{16}|xox[abp]-|PRIVATE KEY'
  co="$(python3 "$PATHS" private-list)" || die "경로 계약을 읽지 못해 회사 식별자 목록 자리를 모릅니다"
  [ -n "$co" ] || { echo "ℹ️  회사 식별자 목록(company-patterns)이 없어 회사 식별자 검사만 건너뜁니다"; co=/dev/null; }
  [ "$co" = /dev/null ] || { [ -s "$co" ] && ! grep -qE $'^$|^[[:space:]]|[[:space:]]$|\r|\xef\xbb\xbf' "$co"; } || die "$co 가 비었거나 빈 줄 · 줄 앞뒤 공백 · CR · BOM이 있습니다(보이지 않는 글자는 그 패턴을 조용히 끕니다). 한 줄에 정규식 하나로 고치세요"
  rc=0; hits="$(grep -rEn -e "$pat" -f "$co" "$REPO" --exclude-dir=.git --exclude-dir=.pending --exclude=sync.sh --exclude=README.md)" || rc=$?
  [ "$rc" -le 1 ] || die "검사 grep이 실패했습니다(rc=$rc). 위 grep 오류 줄의 파일을 확인하세요(목록 파일이면 정규식 · 읽기 권한)"   # 오류(2)를 「걸린 것 없음」(1)으로 읽으면 비밀값 검사까지 꺼진다
  [ "$rc" -eq 1 ] || { echo "$hits" | cut -c1-200; die "비밀값 또는 회사 식별자로 보이는 문자열이 있습니다. 위 파일을 확인한 뒤 다시 실행하세요"; }   # <<< secret-scan
fi

# ── 3. 변경 검사 ─────────────────────────────────────────────
cd "$REPO"
if [ -n "$(git status --porcelain -- . ':!.pending')" ]; then
  if ! drop_if_same; then
    git status --short -- . ':!.pending'
    echo "  까닭: $WHY"
    die "이 맥의 변경이 레포에 반영됐습니다. git diff 로 확인 → commit·push 후 다시 ./sync.sh"
  fi
fi

# ── 4. pull ─────────────────────────────────────────────────
if [ -n "$TARGET" ]; then   # 위에서 견준 커밋을 그대로 받는다. pull을 다시 부르면 그 사이 바뀐 원격을 받을 수 있다
  git -C "$TOP" merge --ff-only --quiet "$TARGET" || die "pull 실패. 충돌을 해결한 뒤 다시 실행하세요"
elif git -C "$TOP" rev-parse --abbrev-ref '@{u}' >/dev/null 2>&1; then
  git -C "$TOP" pull --rebase --ff-only --quiet || die "pull 실패. 충돌을 해결한 뒤 다시 실행하세요"
else
  echo "ℹ️  upstream 이 없어 pull 을 건너뜁니다"
fi

# ── 5. import ───────────────────────────────────────────────
for f in "$C/settings.json" "$CCS/settings.json" "$C/CLAUDE.md" "$ZSHRC" $(for x in $CONFIG_FILES; do printf '%s ' "$HOME/.config/$x"; done); do
  [ -L "$f" ] && die "$f 가 심볼릭 링크입니다. 이 스크립트는 복사 방식만 지원합니다"
done

settings_py import "$REPO"
P="$REPO/.pending"
for s in $STATUS_SCRIPTS; do
  cmp -s "$REPO/claude/$s" "$C/$s" 2>/dev/null \
    || { echo "── $s 변경 ──"; echo "$s" >> "$P/changed"; }
done
for f in $CONFIG_FILES; do
  if ! cmp -s "$REPO/$f" "$HOME/.config/$f" 2>/dev/null; then
    echo "── $f 변경 ──"
    [ -f "$HOME/.config/$f" ] && { diff -u "$HOME/.config/$f" "$REPO/$f" | head -40 || true; }
    echo "$f" >> "$P/changed"
  fi
done
if ! zshrc_has_alias; then
  echo "── ~/.zshrc 끝에 alias source 줄 추가 ──"
  echo "  $ALIAS_SRC"
  echo "zshrc" >> "$P/changed"
fi

if [ -s "$P/changed" ]; then
  echo
  echo "위 항목(실행되는 설정)이 바뀝니다: $(tr '\n' ' ' < "$P/changed")"
  if [ $YES -eq 1 ]; then
    echo "--yes: 확인 없이 적용합니다"
  else
    read -r -p "적용할까요? [y/N] " ans < /dev/tty
    [ "$ans" = "y" ] || { rm -rf "$P"; die "취소했습니다. 이 맥은 그대로입니다"; }
  fi
fi

BK="$C/backups/dotfiles-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BK" && chmod 700 "$BK"
for f in "$C/settings.json" "$CCS/settings.json" "$C/CLAUDE.md" $(for s in $STATUS_SCRIPTS; do printf '%s ' "$C/$s"; done) \
         "$ZSHRC" $(for x in $CONFIG_FILES; do printf '%s ' "$HOME/.config/$x"; done); do
  [ -f "$f" ] && cp "$f" "$BK/" || true
done

mkdir -p "$C/skills" "$CCS" "$A/skills"
cp "$P/settings.json" "$C/settings.json"
[ -f "$P/ccstatusline.json" ] && cp "$P/ccstatusline.json" "$CCS/settings.json"
cp "$REPO/claude/CLAUDE.md" "$C/CLAUDE.md"
[ -d "$REPO/claude/output-styles" ] && mkdir -p "$C/output-styles" && cp "$REPO"/claude/output-styles/*.md "$C/output-styles/"
for x in $EXTRA_FILES; do [ -f "$REPO/claude/$x" ] && mkdir -p "$(dirname "$C/$x")" && cp "$REPO/claude/$x" "$C/$x"; done
[ -f "$C/bin/daily-hub" ] && chmod +x "$C/bin/daily-hub"
for s in $STATUS_SCRIPTS; do
  cp "$REPO/claude/$s" "$C/$s" && chmod +x "$C/$s"
done
for f in $CONFIG_FILES; do
  mkdir -p "$(dirname "$HOME/.config/$f")" && cp "$REPO/$f" "$HOME/.config/$f"
done
zshrc_add_alias

for d in "$REPO"/claude/skills/*/; do
  n="$(basename "$d")"
  rm -rf "$C/skills/$n" && cp -R "${d%/}" "$C/skills/$n"
done
for d in "$REPO"/agents/skills/*/; do
  n="$(basename "$d")"
  relink=0
  if [ ! -e "$REPO/claude/skills/$n" ] && [ -d "$C/skills/$n" ] && [ ! -L "$C/skills/$n" ]; then   # 레포에 두 벌이면 일부러 둔 것
    # 새로 깔기 전의 짝과도 견준다. 레포에 새 판이 온 때 옛 판끼리 같은 사본이 남지 않게
    if same_skill "$C/skills/$n" "$A/skills/$n" || same_skill "$C/skills/$n" "${d%/}"; then
      relink=1
    else
      echo "⚠️  스킬 $n: ~/.claude/skills와 ~/.agents/skills의 내용이 달라 그대로 둡니다"
    fi
  fi
  rm -rf "$A/skills/$n" && cp -R "${d%/}" "$A/skills/$n"
  if [ $relink -eq 1 ]; then
    mkdir -p "$BK/skills"
    mv "$C/skills/$n" "$BK/skills/$n"
    echo "ℹ️  스킬 $n: 같은 사본을 링크로 바꿨습니다(옛 폴더: $BK/skills/$n)"
  fi
  [ -e "$C/skills/$n" ] || ln -s "../../.agents/skills/$n" "$C/skills/$n"   # 이미 실폴더면 그쪽이 정본
done
herdr_skill
[ -f "$REPO/agents/skill-lock.json" ] && cp "$REPO/agents/skill-lock.json" "$A/.skill-lock.json"

while IFS=$'\t' read -r name cfg; do
  [ -n "$name" ] && claude mcp add-json --scope user "$name" "$cfg"
done < "$P/mcp-add.tsv"

if grep -rqs "__HOME__" "$C/settings.json" "$CCS/settings.json"; then
  die "__HOME__ 자리표시가 남았습니다. 백업: $BK"
fi
rm -rf "$P"

# ── 6. 안내 ─────────────────────────────────────────────────
echo "✅ 완료 (백업: $BK)"
echo "   1) Claude Code 를 재시작하세요. 플러그인은 첫 세션에서 자동으로 받습니다(안 보이면 /reload-plugins)"
echo "   2) /status 로 설정 출처를 확인하세요. 회사 managed 정책이 있으면 일부 키는 그쪽이 이깁니다"

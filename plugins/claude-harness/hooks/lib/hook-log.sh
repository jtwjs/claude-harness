# 훅 발화 기록 — 지금 모델에서 그 훅이 아직 일을 하는지 근거를 쌓는다(0.27.0).
# 설명은 파일 끝에 있다. 훅마다 읽히는 파일이라, 푸는 데 시간이 드는 긴 주석을 return 뒤에 둔다
HOOK_LOG_DIR="$HOME/.claude/harness-hook-log"
hook_now_ms() { python3 -c 'import time; print(int(time.time()*1000))' 2>/dev/null || echo 0; }
# 훅 입력에서 글자 값 하나를 HOOK_FIELD 에 둔다. 못 찾으면 빈 값. 새 프로세스를 띄우지 않는다.
#   입력 전체가 아니라 hook_log 가 자른 앞 4,000자만 받는다(긴 Write 입력). 명령 글 안의 "session_id" 는 JSON 에서 따옴표가 \" 로 적혀 안 걸린다
hook_field() { # $1 훅 입력의 앞부분 · $2 칸 이름
  local rest="$1" re='^[[:space:]]*:[[:space:]]*"([^"]*)"'
  HOOK_FIELD=""
  case "$rest" in *"\"$2\""*) rest="${rest#*\"$2\"}" ;; *) return 0 ;; esac
  # 실제 입력은 거의 이 두 꼴이다. 정규식은 부를 때마다 느리다
  case "$rest" in
    ':"'*'"'*) rest="${rest#??}"; HOOK_FIELD="${rest%%\"*}" ;;
    ': "'*'"'*) rest="${rest#???}"; HOOK_FIELD="${rest%%\"*}" ;;
    *) [[ "$rest" =~ $re ]] && HOOK_FIELD="${BASH_REMATCH[1]}" ;;
  esac
  return 0
}
# 세션 칸의 값을 HOOK_SID 에 둔다. 시험으로 돈 셸 명령이면 test, 아니면 session_id. 못 찾거나 허용하지 않는 글자가 있으면 빈 값
hook_sid() { # $1 훅 입력의 앞부분
  HOOK_SID=""
  hook_field "$1" tool_name; HOOK_TOOL="$HOOK_FIELD"
  if [ "$HOOK_FIELD" = Bash ]; then
    hook_field "$1" transcript_path
    # 역슬래시가 든 경로는 JSON 을 풀어야 읽혀서 있는지 못 본다. 실제 줄을 시험으로 세지 않게 test 로 적지 않는다
    case "$HOOK_FIELD" in *\\*) ;; *) [ -f "$HOOK_FIELD" ] || { HOOK_SID=test; return 0; } ;; esac
  fi
  hook_field "$1" session_id
  # 글자를 다 적는다 — a-z 같은 범위는 로캘에 따라 다른 글자까지 받을 수 있다
  case "$HOOK_FIELD" in
    *[!0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_-]*) ;;
    *) HOOK_SID="$HOOK_FIELD" ;;
  esac
}
# 부른 번호를 HOOK_CALL 에 둔다. 못 찾거나 틀릴 수 있으면 빈 값 — 틀린 번호는 빈 칸보다 나쁘다. 새 프로세스를 띄우지 않는다.
#   자세한 것은 파일 끝에 있다
hook_call() {
  local LC_ALL=C part re='^[[:space:]]*:[[:space:]]*"([^"]*)"'
  HOOK_CALL=""
  if [ -n "${HOOK_MORE:-}" ]; then part=""
  elif [ "${#HOOK_INPUT}" -le 4000 ]; then part="$HOOK_INPUT"
  else part="${HOOK_INPUT: -1000}"
  fi
  case "$part" in
    *'"tool_use_id"'*) ;;
    *) part="${HOOK_INPUT:0:4000}"; part="${part%%\"tool_input\"*}" ;;
  esac
  case "$part" in *'"tool_use_id"'*) part="${part##*\"tool_use_id\"}" ;; *) return 0 ;; esac
  [[ "$part" =~ $re ]] && part="${BASH_REMATCH[1]}" || return 0
  case "$part" in
    *[!0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_-]*) ;;
    *) [ "${#part}" -gt 80 ] || HOOK_CALL="$part" ;;
  esac
}
# 훅 파일이 이 플러그인 안이면 HOOK_ORIGIN 에 harness, 밖이거나 모르면 project. 링크는 가리키는 파일로 본다.
#   rule_log.py 의 origin_column 과 답이 같아야 한다. 프로세스는 훅 파일이 링크일 때만 띄운다(readlink)
hook_origin() { # $1 훅 파일
  local file="$1" root="$HOOK_LIB_DIR/../.." dir to
  HOOK_ORIGIN=project
  [ -f "$file" ] || return 0
  while [ -L "$file" ]; do
    to=$(readlink "$file") || return 0
    case "$to" in /*) file="$to" ;; *) file="${file%/*}/$to" ;; esac
  done
  # 위 폴더로 하나씩 올라가며 같은 폴더인지 본다. 경로 글자가 아니라 폴더 자체를 견줘서 길 위의 링크도 풀린다
  dir="${file%/*}/."
  while :; do
    [ "$dir" -ef "$root" ] && { HOOK_ORIGIN=harness; return 0; }
    [ "$dir" -ef "$dir/.." ] && return 0
    [ -d "$dir/.." ] || return 0
    dir="$dir/.."
  done
}
# 드물게 쓰는 함수(hook-stage.sh). 이 파일은 훅마다 읽혀서 글자가 늘면 모든 훅이 느려진다
hook_rare() { # $1 physical · join · stage_command · 나머지는 그 함수의 인자
  HOOK_PHYS=""; HOOK_JOIN=""
  . "$HOOK_LIB_DIR/hook-stage.sh" 2>/dev/null || return 0
  "hook_$@"
}
# 위로 올라가며 .git 이 있는 폴더를 찾아 HOOK_TOP 에 둔다. 없으면 빈 값. 지나온 폴더에 링크가 있으면 HOOK_LINK=1
hook_climb() { # $1 폴더(절대 경로)
  local dir="${1%/}"
  HOOK_TOP=""; HOOK_LINK=""
  while :; do
    if [[ -L "$dir" ]]; then HOOK_LINK=1; fi
    if [[ -f "$dir/.git" ]] || [[ -e "$dir/.git/HEAD" ]]; then HOOK_TOP="$dir"; return 0; fi
    [[ -n "$dir" ]] || return 0
    dir="${dir%/*}"
  done
}
# 폴더의 브랜치 · 단계 · 단계를 안 법 · 본 클론 이름 · 트랙을 HOOK_BRANCH · HOOK_STAGE · HOOK_STAGE_BY · HOOK_MAIN · HOOK_TRACK 에 둔다. 파일만 읽고 프로세스를 띄우지 않는다.
#   못 읽는 파일의 오류 글이 표준 오류로 나온다. 부르는 쪽이 2>/dev/null 을 붙인다. 읽을 때마다 붙이면 느리다
#   답은 rule_log.py 의 Repo · stage_file.py 의 read · track_file.py 의 read 와 같아야 한다. 한쪽을 고치면 다른 쪽도 고친다
hook_place() { # $1 폴더
  local dir="$1" git common line="" more="" branch stage
  HOOK_BRANCH=""; HOOK_STAGE="단계 밖"; HOOK_STAGE_BY=""; HOOK_MAIN=""; HOOK_TRACK="모름"; HOOK_TOP=""
  case "$dir" in /*) ;; *) return 0 ;; esac
  case "$dir/" in */./*|*/../*) hook_rare physical "$dir"; dir="${HOOK_PHYS:-$dir}" ;; esac
  hook_climb "$dir"
  # 링크를 지나왔으면 위 폴더와 이름이 글자와 다르다. 풀어서 다시 올라간다
  if [[ -n "$HOOK_LINK" ]]; then hook_rare physical "$dir"; [[ -z "$HOOK_PHYS" ]] || hook_climb "$HOOK_PHYS"; fi
  [[ -n "$HOOK_TOP" ]] || return 0
  git="$HOOK_TOP/.git"
  if [[ -f "$git" ]]; then   # 워크트리 · 서브모듈 · 따로 둔 git 폴더
    IFS= read -r line <"$git" || :
    case "$line" in
      "gitdir: /"*) git="${line#gitdir: }" ;;
      "gitdir: "?*) hook_rare join "$HOOK_TOP" "${line#gitdir: }"; git="$HOOK_JOIN" ;;
      *) git="" ;;
    esac
    [[ -n "$git" ]] && [[ -e "$git/HEAD" ]] || { HOOK_TOP=""; return 0; }
  elif [[ -L "$git" ]]; then
    hook_rare physical "$git"; git="${HOOK_PHYS:-$git}"
  fi
  common="$git"; line=""
  if [[ -f "$git/commondir" ]]; then
    IFS= read -r line <"$git/commondir" || :
    case "$line" in ../..) common="${git%/*/*}" ;; *) hook_rare join "$git" "$line"; common="$HOOK_JOIN" ;; esac
  fi
  case "$common" in
    */.git) common="${common%/.git}"; HOOK_MAIN="${common##*/}" ;;
    *) HOOK_MAIN="${HOOK_TOP##*/}" ;;
  esac
  HOOK_MAIN="${HOOK_MAIN//$'\t'/ }"
  line=""; IFS= read -r line <"$git/HEAD" || :
  # .invalid 는 참조를 표로 두는 git 폴더(reftable)가 적어 두는 가짜 이름이다
  case "$line" in "ref: refs/heads/.invalid") ;; "ref: refs/heads/"*) HOOK_BRANCH="${line#ref: refs/heads/}"; HOOK_BRANCH="${HOOK_BRANCH//$'\t'/ }" ;; esac
  git="$git/claude-harness"
  if [[ -n "$HOOK_BRANCH" ]] && [[ ! -L "$git" ]] && [[ -f "$git/track" ]] && [[ ! -L "$git/track" ]]; then
    # 줄 끝까지 통째로 받는다. NUL 이 있으면 read 가 0 으로 끝난다. 글자를 다 적는 까닭은 hook_sid 에 있다
    line=""; if IFS= read -r -d '' line <"$git/track"; then line=""; fi
    more="${line%$'\n'}"
    case "$more" in
      "$line"|""|-*|*[!0123456789abcdefghijklmnopqrstuvwxyz-]*) ;;
      *) HOOK_TRACK="$more" ;;
    esac
    more=""
  fi
  [[ -f "$HOOK_TOP/.claude/harness.json" ]] || return 0
  HOOK_STAGE="모름"
  [[ -n "$HOOK_BRANCH" ]] && [[ ! -L "$git" ]] && [[ -f "$git/stage" ]] && [[ ! -L "$git/stage" ]] || return 0
  { IFS= read -r line && ! IFS= read -r more && [[ -z "$more" ]]; } <"$git/stage" || return 0
  case "$line" in *$'\t'*$'\t'*) ;; *) return 0 ;; esac
  # read 에 IFS 로 탭을 주면 잇단 탭을 하나로 봐서 빈 칸이 사라진다. 앞 세 칸만 본다
  branch="${line%%$'\t'*}"; line="${line#*$'\t'}"
  stage="${line%%$'\t'*}"; line="${line#*$'\t'}"; line="${line%%$'\t'*}"
  [[ "$branch" == "$HOOK_BRANCH" ]] || return 0
  case "$stage" in 설계|계획|구현|리뷰|회고|마무리) ;; *) return 0 ;; esac
  case "$line" in script|command|moved|conflict) ;; *) return 0 ;; esac
  HOOK_STAGE="$stage"; HOOK_STAGE_BY="$line"
}
# 파일을 쓰는 호출의 단계. 작업 폴더 아래의 자리로 가른다. file_path 가 입력의 앞부분에 없으면 고치지 않는다
hook_stage_file() { # $1 훅 입력의 앞부분
  local file dir
  hook_field "$1" file_path; file="$HOOK_FIELD"
  case "$file" in *\\*) return 0 ;; /*) ;; *) return 0 ;; esac
  # 작업 폴더 아래의 자리로 바꾼다. 링크로 적힌 경로도 맞게 폴더 자체를 견준다
  dir="${file%/*}"
  while [ -n "$dir" ] && ! [ "$dir" -ef "$HOOK_TOP" ]; do dir="${dir%/*}"; done
  [ -n "$dir" ] || return 0
  file="${file#"$dir"/}"
  case "$file" in
    phases/*)
      case "${file##*/}" in step*.md) ;; *) return 0 ;; esac
      case "$HOOK_STAGE" in 설계|회고|마무리) HOOK_STAGE="계획"; HOOK_STAGE_BY=moved ;; esac ;;
    DESIGN-DOC.md|*/DESIGN-DOC.md)
      case "$HOOK_STAGE" in 회고|마무리) HOOK_STAGE_BY=conflict ;; esac ;;
    docs/*|.claude/*) ;;
    *) case "$HOOK_STAGE" in 설계|계획) HOOK_STAGE_BY=conflict ;; esac ;;
  esac
  return 0
}
# 이 호출의 단계(ADR-137). 이 호출이 하는 일로 단계를 고치거나 「어긋나 보임」(conflict)을 붙인다. 파일의 값은 HOOK_STAGE_FILE · HOOK_STAGE_FILE_BY 에 남긴다.
#   셸 명령은 단계를 바꿀 수 있을 때만 hook-stage.sh 를 읽어 가른다. 대부분의 호출에서 값을 안 치르려는 것이다
hook_stage_now() { # $1 훅 입력의 앞부분. HOOK_TOOL 은 hook_sid 가 둔다
  HOOK_STAGE_FILE="$HOOK_STAGE"; HOOK_STAGE_FILE_BY="$HOOK_STAGE_BY"
  case "$HOOK_STAGE" in 모름|"단계 밖") return 0 ;; esac
  case "$HOOK_TOOL:$HOOK_STAGE" in
    Write:구현|Write:리뷰|Edit:구현|Edit:리뷰) return 0 ;;
    Write:*|Edit:*) hook_stage_file "$1"; return 0 ;;
    Bash:마무리) return 0 ;;
    Bash:회고) case "$HOOK_INPUT" in *commit*|*create*) ;; *) return 0 ;; esac ;;
    Bash:*) case "$HOOK_INPUT" in *create*) ;; *) return 0 ;; esac ;;
    *) return 0 ;;
  esac
  hook_rare stage_command
}
# 입력에서 읽는 칸(세션 · 부른 번호 · 끝의 다섯 칸)을 정한다. 끝의 다섯 칸은 입력의 cwd, 못 읽으면 지금 폴더의 것이다
hook_read() { # $1 훅 입력의 앞부분
  local LC_ALL=C   # 부르는 함수들까지 바이트로 본다. 긴 입력이 빠르고, 로캘이 달라도 답이 같다
  hook_sid "$1"
  hook_call
  hook_field "$1" cwd
  case "$HOOK_FIELD" in *\\*) HOOK_FIELD="" ;; /*) [ -d "$HOOK_FIELD" ] || HOOK_FIELD="" ;; *) HOOK_FIELD="" ;; esac
  hook_place "${HOOK_FIELD:-${PWD:-}}" 2>/dev/null
  hook_stage_now "$1"
}
hook_log() { # $1 훅 · $2 결과 · $3 ms(선택, 비우면 HOOK_START 부터 잰다) · $4 상세(선택, 탭·줄바꿈은 공백으로) · $5 출처(선택, harness · gate. 그 밖은 project)
  local detail="${4:-}" repo="${REPO_ROOT:-${CLAUDE_PROJECT_DIR:-${PWD:-}}}" home="${HOME:-}" ms="${3:-}" origin=project now end file; detail="${detail//$'\t'/ }"; detail="${detail//$'\n'/ }"
  # 레포 이름은 basename 대신 치환으로 — 모든 Bash 호출마다 기록해서 프로세스 하나(약 3ms)도 아낀다
  while [ "$repo" != "${repo%/}" ]; do repo="${repo%/}"; done
  while [ "$home" != "${home%/}" ]; do home="${home%/}"; done
  # -ef 는 링크를 거친 홈 폴더도 같은 폴더로 본다(git 은 링크를 푼 경로를 준다)
  if [ -n "$home" ] && { [ "$repo" = "$home" ] || [ "$repo" -ef "$home" ]; }; then
    repo='~'
  else
    repo="${repo##*/}"; repo="${repo//$'\t'/ }"; repo="${repo//$'\n'/ }"; repo="${repo:-?}"
  fi
  # 달 이름은 시각 값(YYYY-MM-DDTHH:MM:SS)의 앞 7자다. 끝 시각(나노초)도 같이 받아 date 를 한 번만 부른다
  now=$(date '+%Y-%m-%dT%H:%M:%S %s%N'); end="${now#* }"; now="${now%% *}"
  if [ -z "$ms" ]; then
    case "${HOOK_START:-x}${end:-x}" in
      *[!0123456789]*) ;;
      *) ms=$(( (end - HOOK_START) / 1000000 )); [ "$ms" -ge 1 ] || ms=1 ;;
    esac
  fi
  if [ -n "${CLAUDE_HARNESS_HOOK_LOG:-}" ]; then
    file="$CLAUDE_HARNESS_HOOK_LOG"
  else
    file="$HOOK_LOG_DIR/${now:0:7}.tsv"
    # 폴더가 없을 때만 만든다(평소엔 프로세스를 늘리지 않는다). 못 만들면 아래 쓰기가 조용히 실패하고 훅은 그대로 끝난다
    [ -d "$HOOK_LOG_DIR" ] || mkdir -m 700 -p "$HOOK_LOG_DIR" 2>/dev/null
    # 달 파일은 없을 때만 0600 으로 만든다(하위 셸 안 umask 라 훅의 umask 는 그대로, 프로세스는 달마다 한 번). 있으면 권한을 안 건드린다
    [ -e "$file" ] || { ( umask 077; : >>"$file" ); } 2>/dev/null || :
  fi
  case "${5:-}" in harness) origin="" ;; gate) origin=gate ;; esac
  HOOK_INPUT="${HOOK_INPUT:-}"
  hook_read "${HOOK_INPUT:0:4000}" || :   # 앞부분은 한 번만 자른다. 긴 입력은 자를 때마다 느리다
  # 리다이렉트 실패(기록 폴더 없음)도 숨기려고 묶음 밖에서 stderr 를 버린다 — `>>f 2>/dev/null` 은 >> 가 먼저라 못 숨긴다
  { printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$now" "$repo" "$1" "$2" "$ms" "${detail:0:200}" "$HOOK_SID" "$HOOK_CALL" "$origin" \
    "$HOOK_BRANCH" "$HOOK_STAGE" "$HOOK_STAGE_BY" "$HOOK_MAIN" "$HOOK_TRACK" \
    >>"$file"; } 2>/dev/null || true
}
# 끝나는 모든 경로에서 한 줄을 남긴다. 훅 맨 위에서 부른다. 자세한 것은 파일 끝에 있다
hook_log_on_exit() { # $1 훅
  HOOK_NAME="$1"; HOOK_RESULT=""; HOOK_MS=""; HOOK_DETAIL=""; HOOK_INPUT=""; HOOK_MORE=""
  # 이 함수를 부른 훅 파일. trap 안에서 구하지 않는다: bash -c 가 불러온 훅이 exit 없이 끝까지 돌면 거기에는 이 파일(플러그인 안)만 남는다
  HOOK_FILE="${BASH_SOURCE[1]:-}"
  # 훅이 도중에 폴더를 옮겨도 같은 파일을 가리키게 절대 경로로 두고, 출처도 여기서 정한다
  case "$HOOK_FILE" in ""|/*) ;; *) HOOK_FILE="$PWD/$HOOK_FILE" ;; esac
  hook_origin "$HOOK_FILE"
  HOOK_START=$(date +%s%N 2>/dev/null)
  trap 'hook_log "$HOOK_NAME" "${HOOK_RESULT:-unknown}" "$HOOK_MS" "$HOOK_DETAIL" "$HOOK_ORIGIN"; hook_log_deny' EXIT
}
# 입력을 두 번에 나눠 받는다(워크트리 훅 셋). 일찍 끝나는 길은 기록이 보는 앞부분만 있으면 된다. 통째로 read 하면 긴 Write 에서 느리다.
hook_read_head() { # 앞부분만 HOOK_INPUT 에. 뒤가 더 있으면 HOOK_MORE=1
  HOOK_MORE=""
  IFS= read -r -d '' -n 4000 HOOK_INPUT 2>/dev/null && HOOK_MORE=1
  return 0
}
# 나머지를 붙인다. 글자 수로 가르지 않는다: read -n 은 bash 3.2 에서 바이트로 세어, 한글이 든 입력은 4,000자보다 짧게 끊긴다
hook_read_rest() {
  [ -z "$HOOK_MORE" ] || HOOK_INPUT="$HOOK_INPUT$(cat 2>/dev/null || true)"
  HOOK_MORE=""
}
HOOK_LIB_DIR="${BASH_SOURCE[0]%/*}"
hook_log_deny() {
  [ "$HOOK_RESULT" = blocked ] && command -v python3 >/dev/null 2>&1 || return 0
  # 앞의 값은 hook_log 가 레포 칸에 쓰는 그 값, 뒤의 값은 하네스 훅인지 가르는 재료다. 경로는 줄에 남지 않는다. 단계와 트랙은 hook_log 가 정한 그 값이다
  { printf '%s' "$HOOK_INPUT" 2>/dev/null; } | CLAUDE_HARNESS_DENY_REPO="${REPO_ROOT:-${CLAUDE_PROJECT_DIR:-${PWD:-}}}" \
    CLAUDE_HARNESS_DENY_FILE="${HOOK_FILE:-}" CLAUDE_HARNESS_DENY_STAGE="${HOOK_STAGE:-}" CLAUDE_HARNESS_DENY_STAGE_BY="${HOOK_STAGE_BY:-}" \
    CLAUDE_HARNESS_DENY_TRACK="${HOOK_TRACK:-}" python3 "$HOOK_LIB_DIR/rule_log.py" deny "$HOOK_NAME" "$HOOK_DETAIL" >/dev/null
}
return 0
# 여기부터는 설명뿐이다. 셸이 풀지 않는다
# 한 줄 = 시각 \t 레포 \t 훅 \t 결과 \t ms \t 상세 \t 세션 \t 부른 번호 \t 출처 \t 브랜치 \t 단계 \t 단계를 안 법 \t 본 클론 \t 트랙. 세션은 훅 입력의 session_id 이고, 입력을 읽지 않았거나 못 뽑으면 빈 칸이다(0.144.0 앞의 줄에는 이 칸이 없다).
#   셸 명령 훅의 입력에 실제로 있는 대화 기록 파일이 없으면 시험으로 돈 줄이라 session_id 대신 test 를 적는다.
# 부른 번호는 훅 입력의 tool_use_id 다. 못 찾거나 꼴이 다르면 빈 칸이고, 빈 칸은 「모름」이다. 출처는 하네스 훅이면 빈 칸, 플러그인 밖의 훅이거나
#   훅 파일의 자리를 모르면 project, 게이트 스크립트면 gate 다. 두 칸은 1.20.0 앞의 줄에는 없다. 칸의 뜻은 플러그인 폴더의 records.json 이 정본이다
# 끝의 다섯 칸(하네스 레포 ADR-137 · 트랙은 ADR-138)은 훅 입력의 cwd 에서 읽는다. 거기서 못 읽으면 지금 폴더다. 1.22.0 앞의 줄에는 없고, 트랙은 1.23.0부터 있다.
#   브랜치 · 본 클론(이름)은 git 레포 밖이면 빈 칸이다. 단계는 여섯 단계 · 모름 · 단계 밖이고, 단계를 안 법은 모름 · 단계 밖이면 빈 칸이다.
#   트랙은 지휘가 연 트랙의 이름이고, 없거나 못 읽으면 모름이다. 하네스가 없는 레포에서도 읽는다.
#   단계나 트랙을 못 읽거나 틀려도 훅의 판정과 종료 코드는 그대로다
# ms 는 hook_log_on_exit 부터 기록까지 걸린 시간이다. 1 보다 작으면 1 이고, 나노초(%N)를 모르는 date 면 빈 칸이다. 레포 밖에 쌓고(머신 전체) 레포에는 쓰지 않는다.
# 레포 칸은 훅이 정한 레포(REPO_ROOT), 없으면 세션을 연 폴더(CLAUDE_PROJECT_DIR, 없으면 지금 폴더)의 이름이다. 레포가 아닌 폴더도 이름을 적는다.
#   홈 폴더는 이름 대신 ~ 를 적고, 이름이 비면(/) ? 다. 경로는 적지 않는다. 옛 줄의 ? 는 훅이 레포를 정하지 않은 것이다
# 집계는 하네스 레포 scripts/hook-usage.sh. 기록 실패는 훅 동작에 영향을 주지 않는다.
# 자리: 환경변수 CLAUDE_HARNESS_HOOK_LOG 가 있으면 그 파일 하나(시험용). 없으면 ~/.claude/harness-hook-log/<YYYY-MM>.tsv —
#   달마다 파일 하나에 쌓고 크기로 자르지 않는다. 훅은 기록 파일을 지우거나 옮기지 않는다(지우는 일은 기록을 세는 쪽, ADR-090 D1).
#   옛 자리(~/.claude/harness-hook-log.tsv · .1)는 건드리지 않는다
# hook_call
#   실제 입력에서 번호는 도구 입력(tool_input) 뒤에 온다. 도구 입력의 키 이름이 tool_use_id 일 수도 있어서 늘 마지막 것을 쓴다.
#   4,000바이트까지는 전체를, 더 길면 끝 1,000바이트를 본다. 끝에 없거나 끝을 못 받았으면(HOOK_MORE) 앞부분에서 tool_input 앞에 있는 것만 믿는다
#   인자로 받지 않고 HOOK_INPUT 을 바로 본다. LC_ALL=C 는 긴 입력을 글자로 세지 않고 바이트로 자르려는 것이고, 함수가 끝나면 되돌아온다
# hook_log_on_exit
# 끝나는 모든 경로에서 정확히 한 줄(ADR-016 D11). 훅 맨 위에서 부르고, 경로마다 HOOK_RESULT(필요하면 HOOK_MS · HOOK_DETAIL)를
# 정한 뒤 exit 한다. 쓰는 곳이 EXIT trap 하나뿐이라 두 줄이 될 수 없고, 결과를 못 정한 채 끝나도 unknown 으로 남는다.
# 막은 것(blocked)은 규칙 기록에도 한 줄 남긴다(lib/rule_log.py deny, ADR-078). 입력을 읽는 훅은 읽은 입력을 HOOK_INPUT 에 둔다(세션 칸 · 부른 번호 칸 · 거절 줄이 쓴다).
# 입력을 읽고 버리던 훅은 cat 대신 read 로 받는다: $(cat …)는 프로세스가 하나 늘고, 표준 입력이 닫혀 있으면 끝나지 않는다(bash 3.2 에서 잼).
# 원래 종료 코드와 표준 출력은 그대로다 — trap 안에서 exit 하지 않고 출력은 버린다.

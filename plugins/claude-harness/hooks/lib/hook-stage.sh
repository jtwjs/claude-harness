# hook-log.sh 가 드물게 쓰는 함수(하네스 레포 ADR-137). hook_rare 가 필요한 때만 읽는다. 훅마다 읽히는 파일을 작게 두려는 것이다.
# 이어 붙인 경로를 HOOK_JOIN 에 둔다. git 폴더의 파일에 적힌 상대 경로(../..)를 이름을 읽을 수 있게 푼다
hook_join() { # $1 폴더 · $2 경로
  local base="$1" rest="$2"
  case "$rest" in /*) HOOK_JOIN="$rest"; return 0 ;; esac
  while :; do
    case "$rest" in
      ../*) base="${base%/*}"; rest="${rest#../}" ;;
      ..) base="${base%/*}"; rest="" ;;
      *) break ;;
    esac
  done
  HOOK_JOIN="$base${rest:+/$rest}"
}
# 링크를 푼 폴더를 HOOK_PHYS 에 둔다. 못 풀면 빈 값. 옮겨 갔다가 돌아온다 — $(cd …) 는 프로세스가 하나 는다
hook_physical() { # $1 폴더
  local back="${PWD:-}" CDPATH="" OLDPWD=""
  HOOK_PHYS=""
  [ "$back" -ef . ] || return 0   # 돌아올 수 없으면 옮기지 않는다
  cd -P -- "$1" 2>/dev/null || return 0
  HOOK_PHYS="$PWD"
  cd -- "$back" 2>/dev/null || return 0
}
# 셸 명령 글을 HOOK_COMMAND 에 둔다. JSON 의 이스케이프는 풀지 않는다. 뒤를 못 받은 입력이면 받은 데까지다
hook_command() {
  local rest="${HOOK_INPUT:0:16384}" part re='^[[:space:]]*:[[:space:]]*"'
  HOOK_COMMAND=""
  while :; do   # 값이 "command" 인 다른 칸은 건너뛴다
    case "$rest" in *'"command"'*) rest="${rest#*\"command\"}" ;; *) return 0 ;; esac
    case "$rest" in ':"'*) rest="${rest#??}"; break ;; esac   # 실제 입력의 꼴
    part="${rest:0:40}"
    if [[ "$part" =~ $re ]]; then rest="${rest:${#BASH_REMATCH[0]}}"; break; fi
  done
  # 역슬래시가 없는 첫 따옴표에서 끊는다. 까닭은 파일 끝에 있다
  case "$rest" in \"*) return 0 ;; esac
  part="${rest%%[!\\]\"*}"
  HOOK_COMMAND="${rest:0:$((${#part} + 1))}"
}
# 셸 명령의 단계. 회고의 커밋은 「마무리」로 고치고(moved), 그 밖에 PR 만들기는 단계를 두고 conflict 를 붙인다.
hook_stage_command() {
  local head sep word opt end
  hook_command
  # 흔한 꼴은 정규식 없이 가른다. 아래 정규식이 잡는 것의 일부다
  case "$HOOK_STAGE $HOOK_COMMAND" in
    회고*[\ \;\&\|\(]"git commit "*) HOOK_STAGE="마무리"; HOOK_STAGE_BY=moved; return 0 ;;
    회고*) ;;   # 다른 꼴의 커밋이 같이 있으면 커밋이 먼저다
    *[\ \;\&\|\(]"gh pr create "*) HOOK_STAGE_BY=conflict; return 0 ;;
  esac
  # JSON 의 글자로 본다: 줄바꿈은 \n, 줄 이음은 \\\n, 큰따옴표는 \" 다
  head='(^|[^A-Za-z0-9_.-]|\\[nt])'
  sep='([[:space:]]|\\t|\\\\\\n)+'
  word='([^][:space:]"'"'"'\\]|]|\\"[^"]*"|'"'"'[^'"'"']*'"'"'|\\\\.)+'
  opt="((-C|-c|--git-dir|--work-tree|--namespace|--config-env)$sep$word|-$word)"
  end='([][:space:]\\;&|()<>`"'"'"']|$)'
  if [ "$HOOK_STAGE" = "회고" ] && [[ "$HOOK_COMMAND" == *commit* ]] && [[ "$HOOK_COMMAND" =~ ${head}git${sep}(${opt}${sep})*commit${end} ]]; then
    HOOK_STAGE="마무리"; HOOK_STAGE_BY=moved
  elif [[ "$HOOK_COMMAND" == *create* ]] && [[ "$HOOK_COMMAND" =~ ${head}gh${sep}pr${sep}create${end} ]]; then
    HOOK_STAGE_BY=conflict
  fi
  return 0
}
return 0
# 여기부터는 설명뿐이다. 셸이 풀지 않는다
# hook_command
# 앞 16KB 만 본다. 따옴표에서 자르는 일이 길이의 제곱에 가깝게 느려진다. 그 뒤에 있는 커밋과 PR 만들기는 놓치고, 단계는 적힌 그대로 남는다
# 글 안의 따옴표 앞에는 늘 역슬래시가 있다. 역슬래시가 없는 첫 따옴표에서 끊는다. 따옴표마다 하나씩 보면 긴 글에서 몇십 초가 걸린다.
#   글이 역슬래시로 끝나면 바로 뒤의 두 글자(",)가 더 붙는다. 다음 칸의 글까지는 안 간다
# hook_stage_command
#   명령이 하는 일을 해석하지 않고 정해진 글자만 본다. 따옴표 안의 글자도 걸린다. 틀려도 기록의 단계만 틀린다

#!/usr/bin/env bash
# PreToolUse(Bash) — ① 같은 폴더 deny-patterns.yaml 의 사고 패턴 차단 ② owner별 gh 쓰기 계정 확인(~/.claude/gh-accounts.txt)
#   ③ gh pr merge 는 자동 머지 조건(ADR-026 D5)을 못 채우면 트랙 쪽은 차단(꼴만 틀리면 바른 명령 · 아니면 지휘에 보고, ADR-042), 지휘 자리 · 설정 없음은 사람 확인(ask) ④ harness.json guard.prodDb 운영 DB 조회 밖 SQL·운영 프로필 실행 차단
# stdin: { tool_input: { command: "..." } }
# exit 2 = 차단 (Claude가 stderr 메시지를 deny 사유로 인식)
# 판정은 lib/bash_danger.py 한 번에 한다. 이 껍데기는 본체를 부르고, 본체가 죽었을 때의 방향을 정한다.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit block-dangerous-bash   # 끝나는 모든 경로에서 기록 한 줄 — blocked(exit 2) · ask · pass 로 가른다

# 이 훅만 harness.json 게이팅 없이 항상 켜진다. 그래서 꺼지는 조건은 소리 내서 꺼진다 —
# python3 가 없으면 cmd="" 로 조용히 exit 0 하던 것이 "차단이 켜져 있는 줄" 알게 만들었다 (2026-10-08).
if ! command -v python3 >/dev/null 2>&1; then
  # 판정이 파이썬 본체에만 있어서 막지 못하고 지나간다
  printf '{"systemMessage":"⚠️ python3 이 없어 위험한 명령 막기가 꺼져 있다. PR 머지와 운영 DB 도 막지 않는다. python3 을 깔면 돌아온다"}\n'
  HOOK_RESULT=nopython; exit 0
fi

input=$(cat 2>/dev/null || true)
HOOK_INPUT="$input"
HOOKS="$(dirname "${BASH_SOURCE[0]}")"

# PR 머지 — 훅이 그 PR 을 한 번 읽어 머지 조건을 모두 채우면 확인 없이 통과(ADR-026 D5 · ADR-044 · ADR-072 · ADR-077 D6 · ADR-112).
# 조건과 예외는 docs/merge-conditions.md 에 있다.
# 통과 못 하면 판정기가 fix(조건은 채웠고 꼴만 틀림 + 다시 부를 명령) 또는 report(조건 미충족 · 못 읽음)를 낸다. 판정은 lib/pr_merge_ok.py.
# text(머지 명령이 아닌 글 안 머지 글자)는 트랙 쪽에서 머지를 시키지 않고 긴 글을 파일로 넘기라고 차단한다.
# 트랙 쪽(지휘 설정에 seat 가 있고 지금 폴더가 지휘 자리가 아님)은 확인 창 대신 차단(exit 2)한다 — 머지를 정하는 자리는 지휘 하나(ADR-042). 지휘 자리 · 설정 없음은 사람 확인(ask).
# 본체가 죽어도 머지는 지나가지 않는다. 아래 「본체가 죽음」이 머지 글자를 보고 막는다.

# 종료 코드는 본체 것만 본다. 막는 알림은 본체가 stderr 에 쓴다. 표준 출력 첫 줄은 danger<탭>결과<탭>상세<탭>레포 다
out=$(printf '%s' "$input" 2>/dev/null | python3 -I "$HOOKS/lib/bash_danger.py"; exit "${PIPESTATUS[1]}"); rc=$?
first="${out%%$'\n'*}"; rest="${first#danger$'\t'}"
if [ "$rest" != "$first" ]; then
  result="${rest%%$'\t'*}"; rest="${rest#*$'\t'}"
  HOOK_DETAIL="${rest%%$'\t'*}"
  case "$rc:$result" in
    2:blocked|0:pass|0:ask|0:noinput|0:noyaml)
      HOOK_RESULT="$result"
      REPO_ROOT="${rest#*$'\t'}"   # 훅 기록의 레포 칸이 쓴다
      [ "$result" = ask ] && printf '%s\n' "${out#*$'\n'}"
      exit "$rc" ;;
  esac
fi

# 본체가 죽음 — 결과 줄이 없으면 죽은 것이다. 종료 코드로는 못 가른다: 파일을 못 연 python3 도 종료 2 를 낸다.
# 머지와 운영 DB 는 막고, 나머지는 사용자 화면에 경고를 내고 지나간다(하네스 레포 ADR-129 설계).
cmd=$(printf '%s' "$input" | python3 -I -c "import json,sys; print(json.load(sys.stdin).get('tool_input',{}).get('command',''))" 2>/dev/null || echo "")
if [ -n "$cmd" ]; then
  unq=$(printf '%s' "$cmd" | sed -E "s/'[^']*'//g; s/\"[^\"]*\"//g")
else
  cmd="$input"; unq="$input"   # 명령을 못 꺼내면 입력 원문에서 찾는다
fi
if printf '%s' "$unq" | grep -Eq 'gh[[:space:]]+pr[[:space:]]+merge\b'; then
  printf '🚫 차단됨: 위험한 명령 막기가 죽어 PR 머지를 판정하지 못했다\n   머지하지 않고 사람에게 알린다. 훅 파일 lib/bash_danger.py 가 도는지 확인한다\n' >&2
  HOOK_RESULT=blocked HOOK_DETAIL=danger-dead-merge; exit 2
fi
# 운영 DB 설정을 찾는 차례는 본체의 named_repo · judge 와 같다: 명령 머리의 cd · git -C 레포 → 지금 폴더의 레포
tgt=$(printf '%s' "$cmd" | sed -nE 's/^[[:space:]]*cd[[:space:]]+([^;&[:space:]]+)[[:space:]]*(&&|;).*/\1/p; s/^[[:space:]]*git[[:space:]]+-C[[:space:]]+([^;&[:space:]]+).*/\1/p' | head -1)
tgt="${tgt/#\~/$HOME}"
REPO_ROOT=""
[ -n "$tgt" ] && [ -d "$tgt" ] && REPO_ROOT="$(git -C "$tgt" rev-parse --show-toplevel 2>/dev/null)"
[ -f "$REPO_ROOT/.claude/harness.json" ] || REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)"
if [ -n "$REPO_ROOT" ] && [ -f "$REPO_ROOT/.claude/harness.json" ]; then
  prod=$(python3 "$HOOKS/lib/prod_db.py" check "$REPO_ROOT" "$cmd" 2>/dev/null); prc=$?
  if [ "$prc" -eq 3 ] && [ -n "$prod" ]; then   # 켠 레포의 설정이 깨졌다
    printf '🚫 차단됨: %s\n   사유: %s\n' "${prod%%|*}" "${prod#*|}" >&2
    HOOK_RESULT=blocked HOOK_DETAIL=prodDb-config; exit 2
  fi
  if [ "$prc" -ne 0 ]; then
    printf '🚫 차단됨: 운영 DB 가드 오류\n   사유: lib/prod_db.py 가 종료 코드 %s 로 죽었다 — 판별 못 한 명령은 통과시키지 않는다. harness.json guard.prodDb 와 설정 파일을 확인한다\n' "$prc" >&2
    HOOK_RESULT=blocked HOOK_DETAIL=prodDb-error; exit 2
  fi
  if [ -n "$prod" ]; then
    printf '🚫 차단됨: %s\n   사유: %s\n' "${prod%%|*}" "${prod#*|}" >&2
    HOOK_RESULT=blocked HOOK_DETAIL=prodDb; exit 2
  fi
fi
printf '{"systemMessage":"⚠️ 위험한 명령 막기가 죽어 이 명령을 확인하지 못했다. PR 머지와 운영 DB 만 막는다. 훅 파일 lib/bash_danger.py 가 도는지 확인한다"}\n'
HOOK_RESULT=error HOOK_DETAIL=danger-dead; exit 0

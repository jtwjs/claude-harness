# 훅 발화 기록 — 지금 모델에서 그 훅이 아직 일을 하는지 근거를 쌓는다(0.27.0).
# 한 줄 = 시각 \t 레포 \t 훅 \t 결과 \t ms \t 상세. 레포 밖 한 파일에 쌓고(머신 전체) 레포에는 쓰지 않는다.
# 집계는 하네스 레포 scripts/hook-usage.sh. 기록 실패는 훅 동작에 영향을 주지 않는다.
HOOK_LOG_FILE="${CLAUDE_HARNESS_HOOK_LOG:-$HOME/.claude/harness-hook-log.tsv}"
# 크기 상한(바이트). 넘으면 쓰기 전에 지금 파일을 .1 로 옮긴다 — .1 하나만 두므로 둘을 합쳐 상한의 두 배를 넘지 않는다(ADR-018 B-4).
# 2MiB: 2026-11-26~28 기록이 하루 3.5천~11.5천 줄(약 0.19~0.62MB)이고 지운 훅 셋의 줄이 그 절반쯤이라(추정) 많이 쓴 날 기준으로도
#   두 파일에 2주쯤 남는다 — 보류 훅을 2주 더 보는 창(ADR-028 결정 5)
HOOK_LOG_MAX="${CLAUDE_HARNESS_HOOK_LOG_MAX:-2097152}"
hook_now_ms() { python3 -c 'import time; print(int(time.time()*1000))' 2>/dev/null || echo 0; }
hook_log() { # $1 훅 · $2 결과 · $3 ms(선택) · $4 상세(선택, 탭·줄바꿈은 공백으로)
  local detail="${4:-}" repo="${REPO_ROOT:-?}"; detail="${detail//$'\t'/ }"; detail="${detail//$'\n'/ }"
  # 레포 이름은 basename 대신 치환으로 — 이제 모든 Bash 호출마다 기록해서 프로세스 하나(약 3ms)도 아낀다
  # 리다이렉트 실패(기록 폴더 없음)도 숨기려고 묶음 밖에서 stderr 를 버린다 — `>>f 2>/dev/null` 은 >> 가 먼저라 못 숨긴다
  local size; size=$( { wc -c < "$HOOK_LOG_FILE"; } 2>/dev/null ) || size=0   # 파일이 없으면 < 실패 — 같은 까닭으로 묶음 밖에서 버린다
  if [ "${size:-0}" -gt "$HOOK_LOG_MAX" ] 2>/dev/null; then
    # 돌려 쓸 때만 잠근다(mkdir 은 원자적). 잠근 안에서 다시 잰다 — 다른 훅이 먼저 옮긴 작은 새 파일로 .1 을 덮지 않게.
    # 못 잡으면 이번 호출은 건너뛴다. 죽은 프로세스가 남긴 1분 넘은 잠금은 치운다
    find "$HOOK_LOG_FILE.lock" -maxdepth 0 -mmin +1 -exec rmdir {} \; 2>/dev/null
    if mkdir "$HOOK_LOG_FILE.lock" 2>/dev/null; then
      size=$( { wc -c < "$HOOK_LOG_FILE"; } 2>/dev/null ) || size=0
      [ "${size:-0}" -gt "$HOOK_LOG_MAX" ] 2>/dev/null && mv -f "$HOOK_LOG_FILE" "$HOOK_LOG_FILE.1" 2>/dev/null
      rmdir "$HOOK_LOG_FILE.lock" 2>/dev/null
    fi
  fi
  { printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$(date +%Y-%m-%dT%H:%M:%S)" "${repo##*/}" "$1" "$2" "${3:-}" "${detail:0:200}" \
    >>"$HOOK_LOG_FILE"; } 2>/dev/null || true
}
# 끝나는 모든 경로에서 정확히 한 줄(ADR-016 D11). 훅 맨 위에서 부르고, 경로마다 HOOK_RESULT(필요하면 HOOK_MS · HOOK_DETAIL)를
# 정한 뒤 exit 한다. 쓰는 곳이 EXIT trap 하나뿐이라 두 줄이 될 수 없고, 결과를 못 정한 채 끝나도 unknown 으로 남는다.
# 막은 것(blocked)은 규칙 기록에도 한 줄 남긴다(lib/rule_log.py deny, ADR-078). 막는 훅은 읽은 입력을 HOOK_INPUT 에 둔다.
# 원래 종료 코드와 표준 출력은 그대로다 — trap 안에서 exit 하지 않고 출력은 버린다.
hook_log_on_exit() { # $1 훅
  HOOK_NAME="$1"; HOOK_RESULT=""; HOOK_MS=""; HOOK_DETAIL=""; HOOK_INPUT=""
  trap 'hook_log "$HOOK_NAME" "${HOOK_RESULT:-unknown}" "$HOOK_MS" "$HOOK_DETAIL"; hook_log_deny' EXIT
}
HOOK_LIB_DIR="${BASH_SOURCE[0]%/*}"
hook_log_deny() {
  [ "$HOOK_RESULT" = blocked ] && command -v python3 >/dev/null 2>&1 || return 0
  { printf '%s' "$HOOK_INPUT" 2>/dev/null; } | python3 "$HOOK_LIB_DIR/rule_log.py" deny "$HOOK_NAME" "$HOOK_DETAIL" >/dev/null
}

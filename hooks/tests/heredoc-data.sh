# heredoc 데이터 — 차단 훅은 실행되지 않는 heredoc 본문 줄을 명령으로 읽지 않는다(hfp ADR-069 결정 4). test.sh 가 source 한다.
# 셸 낱말(sh · bash · zsh · dash · ksh · ssh · source · . · eval · exec · xargs)이나 경로 명령이 명령에 있으면 지금처럼 막는다.
# 명령은 문자열로만 넘긴다 — 실제로 읽거나 지우지 않는다.
printf '\n[heredoc-data] heredoc 데이터 — 본문 글자는 통과 · 실행되는 꼴은 그대로 막힘\n'

_hd() { # $1 이름  $2 기대 종료(0|2)  $3… 명령들 — 모두 기대와 같아야 통과
  local name="$1" want="$2" fails="" c code; shift 2
  [ -d "$TMP/none/.git" ] || { mkdir -p "$TMP/none/src" && (cd "$TMP/none" && git init -q); }
  for c in "$@"; do
    (cd "$TMP/none" && printf '%s' "$c" | python3 -c 'import json,sys; print(json.dumps({"tool_input":{"command":sys.stdin.read()}}))' \
      | bash "$HOOKS/block-dangerous-bash.sh" >/dev/null 2>&1); code=$?
    [ "$code" = "$want" ] || fails="$fails [exit $code: $(printf '%s' "$c" | head -c 60 | tr '\n' '/')]"
  done
  if [ -z "$fails" ]; then ok "$name"; else bad "$name" "$fails"; fi
}

# ── 빈 값 · 경계: 데이터 줄은 통과(AC-7) ──
_hd "hd-data-line-start-pass — heredoc 본문 줄 처음의 읽기 글자는 데이터다" 0 \
  $'cat > /tmp/hd-n.md <<\'EOF\'\ncat .env 는 막힌다\nEOF'
_hd "hd-data-backtick-pass — heredoc 본문의 백틱 속 읽기 글자는 데이터다" 0 \
  $'cat > /tmp/hd-n.md <<\'EOF\'\n- 예: `cat .env` 는 막힌다\nEOF'
_hd "hd-data-rm-pass — heredoc 본문의 재귀 강제 삭제 글자는 데이터다" 0 \
  $'cat > /tmp/hd-n.md <<\'EOF\'\nrm -rf build 는 막힌다\nEOF' \
  $'git commit -q -F - <<\'EOF\'\nfix: (rm -rf) 오탐\nEOF'

# ── 비정상 입력: 끝 표시가 없으면 비우지 않는다 ──
_hd "hd-unclosed-still-block — 끝 표시 없는 heredoc 본문은 비우지 않고 막는다" 2 \
  $'cat > /tmp/hd-n.md <<\'EOF\'\ncat .env'

# ── 실패 경로: 진짜 읽기는 그대로 막힌다(AC-8) ──
_hd "hd-real-read-still-block — 명령 자리의 진짜 읽기 · heredoc 앞뒤 줄의 읽기는 막는다" 2 \
  'cat .env' \
  'cd /tmp && cat .env' \
  'echo x | head .env' \
  $'cat > /tmp/hd-n.md <<\'EOF\'\nhello\nEOF\ncat .env' \
  $'cat > /tmp/hd-n.md <<\'EOF\' && cat .env\nhello\nEOF'

# ── 상태 전이: 본문이 셸로 가거나 실행될 수 있으면 비우지 않는다(AC-8) ──
_hd "hd-shell-fed-still-block — 셸 · ssh 가 받는 본문 · 셸로 파이프한 본문 · 쓴 뒤 실행 · 명령 자리 \$( 는 막는다" 2 \
  $'bash <<\'EOF\'\ncat .env\nEOF' \
  $'ssh h <<\'EOF\'\ncat .env\nEOF' \
  $'sudo bash <<\'EOF\'\nrm -rf /x\nEOF' \
  $'cat <<\'EOF\' | bash\ncat .env\nEOF' \
  $'cat > /tmp/hd-x.sh <<\'EOF\'\ncat .env\nEOF\nbash /tmp/hd-x.sh' \
  $'cat > hd-x.sh <<\'EOF\'\ncat .env\nEOF\n./hd-x.sh' \
  $'$(cat <<\'EOF\'\ncat .env\nEOF\n)'

# ── 재판정(검증 세션 찔러보기): 셸 낱말이 낱말 꼴이 아니어도 비우지 않는다 ──
_hd "hd-shell-hidden-still-block — 괄호 · \$( · 붙은 << · 따옴표 · 역슬래시로 가린 셸, sudo · env 뒤 경로 명령도 막는다" 2 \
  $'(bash <<\'EOF\'\ncat .env\nEOF\n)' \
  $'echo "$(bash <<\'EOF\'\ncat .env\nEOF\n)"' \
  $'x=$(bash <<\'EOF\'\ncat .env\nEOF\n)' \
  $'bash<<\'EOF\'\ncat .env\nEOF' \
  $'"bash" <<\'EOF\'\ncat .env\nEOF' \
  $'\\bash <<\'EOF\'\ncat .env\nEOF' \
  $'cat > hd-x.sh <<\'EOF\'\ncat .env\nEOF\nchmod +x hd-x.sh && sudo ./hd-x.sh' \
  $'cat > /tmp/hd-x.sh <<\'EOF\'\ncat .env\nEOF\nenv /tmp/hd-x.sh'
_hd "hd-data-shell-word-in-body-pass — 본문 안의 셸 낱말 글자는 비우기를 막지 않는다" 0 \
  $'cat > /tmp/hd-n.md <<\'EOF\'\nbash x.sh 뒤 cat .env 는 막힌다\nEOF'

# ── 리뷰 76404f8-1: heredoc 읽기가 bash와 다른 꼴은 비우지 않는다 ──
_hd "hd-misparse-still-block — 주석 뒤 << · 끝 표시 가운데 따옴표는 heredoc으로 보지 않고 막는다" 2 \
  $'true # <<EOF\ncat .env\nEOF' \
  $'echo hi # see <<EOF\ncat .env\nEOF' \
  $'cat <<EOF\'X\'\nhi\nEOFX\ncat .env\nEOF\'X\''
_hd "hd-data-quoted-delim-pass — 통째로 따옴표 친 끝 표시 · 본문의 # 줄은 그대로 데이터다" 0 \
  $'cat > /tmp/hd-n.md <<"EOF"\ncat .env 는 막힌다\nEOF' \
  $'cat > /tmp/hd-n.md <<\'EOF\'\n# 제목: cat .env\nEOF'

# ── 리뷰 76404f8-2 · 열린 질문 4 = A: 명령이 모두 데이터만 다루는 것일 때만 비운다 ──
_hd "hd-allow-data-commands-pass — cat · tee · git add/commit/push · gh · cd · mkdir 만 있으면 본문은 데이터다" 0 \
  $'mkdir -p /tmp/hd-d && cat > /tmp/hd-d/n.md <<\'EOF\'\n- `cat .env` 는 막힌다\nEOF\ngit add -A && git commit -q -F /tmp/hd-d/n.md' \
  $'git add -A && git commit -q -F - <<\'EOF\'\nfix: (rm -rf) 오탐\nEOF\ngit push -q origin HEAD' \
  $'git commit -q -m "$(cat <<\'EOF\'\nfix: (rm -rf) 글자\nEOF\n)"' \
  $'gh pr create -R o/r --title t --body "$(cat <<\'EOF\'\n- `cat .env` 오탐\nEOF\n)"' \
  $'tee /tmp/hd-n.md <<\'EOF\' >/dev/null\n`cat .env`\nEOF'
_hd "hd-unknown-runner-still-block — 목록 밖 명령(sudo -s · sudo -i · at · parallel · fish · make · python3 · node 같은 인터프리터)이 있으면 비우지 않는다" 2 \
  $'sudo -s <<\'EOF\'\nrm -rf /x\nEOF' \
  $'sudo -i <<\'EOF\'\ncat .env\nEOF' \
  $'at now <<\'EOF\'\nrm -rf /x\nEOF' \
  $'parallel <<\'EOF\'\nrm -rf /x\nEOF' \
  $'fish <<\'EOF\'\nrm -rf /x\nEOF' \
  $'cat > Makefile <<\'EOF\'\nall:\n\trm -rf /x\nEOF\nmake' \
  $'python3 run.py <<\'EOF\'\ncat .env\nEOF' \
  $'python3 - <<\'PY\'\n# (cat .env) 예시\nPY' \
  $'cd /tmp && node - <<\'JS\'\n// (cat .env)\nJS'
_hd "hd-hook-file-still-block — git 훅 자리(.git/ · .husky/)에 쓰는 heredoc은 비우지 않는다" 2 \
  $'cat > .git/hooks/pre-commit <<\'EOF\'\nrm -rf /x\nEOF\ngit commit -q -m x' \
  $'tee .husky/pre-commit <<\'EOF\'\ncat .env\nEOF'

# ── 리뷰 2회차(e1b39f4): 목록 명령 안에 숨은 실행 경로 ──
_hd "hd-backtick-arg-still-block — 인자 자리 백틱 안의 명령(. 파일)도 명령 자리로 본다(e1b39f4-1)" 2 \
  $'cat > /tmp/hd-x <<\'EOF\'\nrm -rf /x\nEOF\necho "`. /tmp/hd-x`"' \
  $'cat > /tmp/hd-x <<\'EOF\'\nrm -rf /x\nEOF\ngit commit -q -m "`. /tmp/hd-x`"'
_hd "hd-hook-dir-still-block — cd .git 뒤 상대 경로 · .githooks · core.hooksPath 로 훅 자리에 쓰면 비우지 않는다(e1b39f4-2)" 2 \
  $'cd .git && cat > hooks/pre-commit <<\'EOF\'\nrm -rf /x\nEOF\ncd .. && git commit -q -m x' \
  $'cd .git && cat > hooks/pre-commit <<\'EOF\'\ncat .env\nEOF' \
  $'cat > .githooks/pre-commit <<\'EOF\'\nrm -rf /x\nEOF\ngit commit -q -m x' \
  $'cat > /tmp/hd-h/pre-commit <<\'EOF\'\nrm -rf /x\nEOF\ngit -c core.hooksPath=/tmp/hd-h commit -q -m x'
_hd "hd-self-runner-still-block — 앞에 붙은 대입(GIT_EDITOR 등) · gh alias · gh extension 은 비우지 않는다(e1b39f4-3)" 2 \
  $'cat > /tmp/hd-x <<\'EOF\'\nrm -rf /x\nEOF\nGIT_EDITOR=\'.$IFS/tmp/hd-x\' git commit -q' \
  $'cat > /tmp/hd-x <<\'EOF\'\nrm -rf /x\nEOF\nGIT_SSH_COMMAND=\'.$IFS/tmp/hd-x\' git push -q' \
  $'gh alias import - <<\'EOF\'\nzzq: |-\n  ! rm -rf /x\nEOF\ngh zzq' \
  $'gh alias set --shell zzq - <<\'EOF\'\ncat .env\nEOF'
_hd "hd-gh-data-sub-pass — gh pr · issue · api · release 는 그대로 데이터 명령이다" 0 \
  $'gh pr create -R o/r --title t --body-file - <<\'EOF\'\n- `cat .env` 오탐\nEOF' \
  $'gh issue comment 1 -R o/r --body-file - <<\'EOF\'\nrm -rf build 글자\nEOF' \
  $'B=1 && cat > /tmp/hd-n.md <<\'EOF\'\n`cat .env`\nEOF'

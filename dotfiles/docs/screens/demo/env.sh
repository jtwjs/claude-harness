#!/bin/sh
# 가짜 홈에서 명령 하나를 돌린다: env.sh <홈> <명령…>. 바깥 환경 변수(HERDR_* 등)를 모두 버려 쓰던 herdr에 닿지 않는다
home=$1; shift
exec env -i HOME="$home" PATH="$home/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin" SHELL=/bin/zsh LANG=ko_KR.UTF-8 \
  TERM=xterm-256color COLORTERM=truecolor USER=demo LOGNAME=demo PYTHONDONTWRITEBYTECODE=1 \
  SEAT_NOTIFY_LOG="$home/notify.jsonl" CLAUDE_VERIFY_PS="$home/ps-empty.txt" "$@"

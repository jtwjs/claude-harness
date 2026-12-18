# deny rm-recursive-force — 재귀 + 강제 삭제는 경로와 상관없이 막는다(#120). test.sh 가 source 한다(check_deny 를 쓴다).
# -f 없는 rm -r 은 통과(#120 결정 1 B, 사용자). 루트 · 홈은 -f 가 없어도 rm-rf-root-home 이 막는다.
# 명령은 문자열로만 넘긴다 — 실제로 지우지 않는다.
printf '\n[rm-recursive-force] 재귀 강제 삭제 — 경로 무관 차단 · rm -r 단독은 통과\n'

# ── 막을 꼴: 변수 · 따옴표 경로, sh -c 안, xargs, find -exec ──
check_deny 2 'rm -rf "$X/none"'
check_deny 2 "sh -c 'rm -rf \"\$X\"'"
check_deny 2 'ls | xargs rm -rf'
check_deny 2 'find . -name x -exec rm -rf {} +'
# 루트 · 홈은 -f 가 없어도 막는다(rm-rf-root-home 회귀)
check_deny 2 'rm -r ~'

# ── 통과할 꼴: -r 만(결정 1 B) ──
check_deny 0 'rm -r build'

# ── hfp 되돌림: heredoc 본문 줄도 명령 줄로 읽는다(하네스 레포 ADR-069 결정 4 후속으로 미룸) ──
check_deny 2 $'cat > /tmp/hd-n.md <<\'EOF\'\nrm -rf build 는 막힌다\nEOF'

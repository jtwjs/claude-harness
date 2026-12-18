# 테스트 표가 바뀌었을 때 test_pick.py 가 고르는 묶음을 본다(ADR-030 「표에 줄만 더했을 때」 · ADR-070). test.sh 가 source 한다.
# 임시 git 레포에서 고르기만 하고, 고른 묶음은 돌리지 않는다.
printf '\n[test-pick] 테스트 표가 바뀌었을 때 고르는 묶음\n'
_tp_d=$(mktemp -d "$TMP/_tp_XXXX")
mkdir -p "$_tp_d/hooks/tests"
for _tp_f in a b c; do
  : > "$_tp_d/$_tp_f.txt"
  : > "$_tp_d/hooks/tests/$_tp_f.sh"
done
# 표는 줄마다 인자로 만든다 — ${변수/찾을 글/바꿀 글} 은 찾을 글 안의 / 를 구분자로 읽어 엉뚱한 표가 된다
_tp_tbl() { printf '%s\n' '# 머리 설명' '' "$@"; }
_tp_G=$'@g\ttests/c.sh'; _tp_M=$'hooks/test-map.tsv\tall'; _tp_A=$'a.txt\ttests/a.sh'; _tp_C=$'c.txt\t@g'
_tp_old=$(_tp_tbl "$_tp_G" "$_tp_M" "$_tp_A" "$_tp_C")
printf '%s\n' "$_tp_old" > "$_tp_d/hooks/test-map.tsv"
(cd "$_tp_d" && git init -q && git add -A && git -c user.email=t@t -c user.name=t commit -q -m init)

_tp_pick() { # $1=지금 표의 내용 — test.sh 처럼 레포 루트에서 절대 경로로 부른다
  printf '%s\n' "$1" > "$_tp_d/hooks/test-map.tsv"
  (cd "$_tp_d" && python3 "$TDIR/test_pick.py" HEAD "$_tp_d/hooks/test-map.tsv" "$_tp_d/hooks/tests" 2>&1)
}
_tp_is_pick() { # $1=출력 $2=기대 묶음(줄마다 하나)
  case "$1" in $'pick\t'*) [ "$(printf '%s\n' "$1" | tail -n +2)" = "$2" ] ;; *) false ;; esac
}

out=$(_tp_pick "$_tp_old"$'\nb.txt\ttests/b.sh')
_tp_is_pick "$out" "tests/b.sh" && ok "줄을 더하기만 하면 더한 줄의 묶음만 고른다" || bad "더한 줄의 묶음만 고르지 않음" "[$out]"

# 끝 기준 1: 있던 줄 하나의 묶음을 바꾸면 고친 줄의 묶음만
out=$(_tp_pick "$(_tp_tbl "$_tp_G" "$_tp_M" $'a.txt\ttests/a.sh tests/b.sh' "$_tp_C")")
_tp_is_pick "$out" $'tests/a.sh\ntests/b.sh' && ok "있던 줄을 고치면 고친 줄의 묶음만 고른다" || bad "고친 줄의 묶음만 고르지 않음" "[$out]"

# @ 줄을 고치면 그 묶음 전부. 같은 이름 @ 줄이 둘이면 앞 정의가 덮이니 전부
out=$(_tp_pick "$(_tp_tbl $'@g\ttests/c.sh tests/b.sh' "$_tp_M" "$_tp_A" "$_tp_C")")
_tp_is_pick "$out" $'tests/b.sh\ntests/c.sh' && ok "@ 줄을 고치면 그 묶음을 고른다" || bad "@ 줄을 고쳤는데 그 묶음을 고르지 않음" "[$out]"
out=$(_tp_pick "$_tp_old"$'\n@g\ttests/a.sh')
case "$out" in $'all\t'*) true ;; *) false ;; esac && ok "같은 이름 @ 줄이 둘이면 전부 고른다" || bad "같은 이름 @ 줄이 둘인데 전부 고르지 않음" "[$out]"

# 지우기만 해서 고른 묶음이 없으면 전부 — 「0개 돌고 통과」를 막는다
out=$(_tp_pick "$(_tp_tbl "$_tp_G" "$_tp_M" "$_tp_C")")
case "$out" in $'all\t'*) true ;; *) false ;; esac && ok "줄을 지우기만 하면 전부 고른다" || bad "줄을 지우기만 했는데 전부 고르지 않음" "[$out]"

# 오타: 있는 파일에 하나도 맞지 않는 경로. 묶음 이름은 맞다
# 표에 있는 파일도 바꿔 둔다 — 표만 바뀌면 오타를 놓쳐도 고른 묶음이 없어서 전부 고른다
printf 'x\n' > "$_tp_d/a.txt"
out=$(_tp_pick "$_tp_old"$'\nbb.txt\ttests/b.sh')
case "$out" in $'all\t'*) true ;; *) false ;; esac && ok "더한 줄에 오타가 있으면 전부 고른다" || bad "더한 줄에 오타가 있는데 전부 고르지 않음" "[$out]"
out=$(_tp_pick "$(_tp_tbl "$_tp_G" "$_tp_M" "$_tp_A" $'cc.txt\t@g')")
case "$out" in $'all\t'*) true ;; *) false ;; esac && ok "고친 줄에 오타가 있으면 전부 고른다" || bad "고친 줄에 오타가 있는데 전부 고르지 않음" "[$out]"

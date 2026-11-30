# 테스트 표가 바뀌었을 때 test_pick.py 가 고르는 묶음을 본다(ADR-030 「표에 줄만 더했을 때」). test.sh 가 source 한다.
# 임시 git 레포에서 고르기만 하고, 고른 묶음은 돌리지 않는다.
printf '\n[test-pick] 테스트 표가 바뀌었을 때 고르는 묶음\n'
_tp_d=$(mktemp -d "$TMP/_tp_XXXX")
mkdir -p "$_tp_d/hooks/tests"
for _tp_f in a b c; do
  : > "$_tp_d/$_tp_f.txt"
  : > "$_tp_d/hooks/tests/$_tp_f.sh"
done
_tp_old=$(printf '%s\n' '# 머리 설명' '' $'hooks/test-map.tsv\tall' $'a.txt\ttests/a.sh')
printf '%s\n' "$_tp_old" > "$_tp_d/hooks/test-map.tsv"
(cd "$_tp_d" && git init -q && git add -A && git -c user.email=t@t -c user.name=t commit -q -m init)

_tp_pick() { # $1=지금 표의 내용 — test.sh 처럼 레포 루트에서 절대 경로로 부른다
  printf '%s\n' "$1" > "$_tp_d/hooks/test-map.tsv"
  (cd "$_tp_d" && python3 "$TDIR/test_pick.py" HEAD "$_tp_d/hooks/test-map.tsv" "$_tp_d/hooks/tests" 2>&1)
}

out=$(_tp_pick "$_tp_old"$'\nb.txt\ttests/b.sh')
case "$out" in
  $'pick\t'*) [ "$(printf '%s\n' "$out" | tail -n +2)" = "tests/b.sh" ] ;;
  *) false ;;
esac && ok "줄을 더하기만 하면 더한 줄의 묶음만 고른다" || bad "더한 줄의 묶음만 고르지 않음" "[$out]"

out=$(_tp_pick "${_tp_old%a.sh}b.sh")
case "$out" in $'all\t'*) true ;; *) false ;; esac && ok "있던 줄을 고치면 전부 고른다" || bad "있던 줄을 고쳤는데 전부 고르지 않음" "[$out]"

# 오타: 있는 파일에 하나도 맞지 않는 경로. 묶음 이름은 맞다
# 표에 있는 파일도 바꿔 둔다 — 표만 바뀌면 오타를 놓쳐도 고른 묶음이 없어서 전부 고른다
printf 'x\n' > "$_tp_d/a.txt"
out=$(_tp_pick "$_tp_old"$'\nbb.txt\ttests/b.sh')
case "$out" in $'all\t'*) true ;; *) false ;; esac && ok "더한 줄에 오타가 있으면 전부 고른다" || bad "더한 줄에 오타가 있는데 전부 고르지 않음" "[$out]"

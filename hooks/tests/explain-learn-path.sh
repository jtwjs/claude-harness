# explain 학습용 저장 스크립트 learn_path.py — 세컨드브레인에 쓰지 않는다 · 있던 파일을 덮지 않는다 · 학습용 파일만 목록에 낸다(ADR-033). test.sh 가 source 한다.
# 「필요한 테스트」 (나) 파일을 잃는 문제 · (라) 세컨드브레인 약속을 깨는 문제 + 정상 하나(AC-1 · AC-2 · AC-3).
# HOME · 설정 파일 · 지휘 설정은 모두 임시 폴더다. 실제 ~/.claude 와 실제 저장 폴더를 읽지 않는다.
printf '\n[explain-learn-path] explain 학습용 저장 경로 — 세컨드브레인 막기 · 덮어쓰기 막기\n'
_el_py="$PLUGIN/skills/explain/scripts/learn_path.py"
_el_d="$(cd "$TMP" && pwd -P)/_el_"   # macOS 의 /var → /private/var 링크를 미리 푼 경로. 출력 경로와 글자로 비교한다
rm -rf "$_el_d"; mkdir -p "$_el_d"
_el_day="$(date +%F)"
_el_def() { printf '%s/.local/share/claude-harness/explain-learn' "$1"; }   # $1 HOME → 기본 폴더

_el_run() { # $1 HOME · $2 설정 파일(빈 값이면 변수를 빼서 HOME 의 기본 자리를 본다) · $3 지휘 설정 · 나머지는 스크립트 인자 → _el_out · _el_err · _el_rc
  local h="$1" cfg="$2" cc="$3"; shift 3
  if [ -n "$cfg" ]; then
    _el_out="$(env HOME="$h" CLAUDE_EXPLAIN_LEARN_CONFIG="$cfg" CLAUDE_CONDUCTOR_CONFIG="$cc" python3 "$_el_py" "$@" 2>"$_el_d/err")"; _el_rc=$?
  else
    _el_out="$(env -u CLAUDE_EXPLAIN_LEARN_CONFIG HOME="$h" CLAUDE_CONDUCTOR_CONFIG="$cc" python3 "$_el_py" "$@" 2>"$_el_d/err")"; _el_rc=$?
  fi
  _el_err="$(cat "$_el_d/err")"
}
_el_home() { # $1 이름 → 새 HOME 폴더 경로(세컨드브레인 ~/wiki 에 파일 하나, 지휘 설정은 ~/wiki 를 가리킨다)
  local h="$_el_d/$1"
  mkdir -p "$h/wiki" "$h/conf"
  printf 'keep\n' > "$h/wiki/note.md"
  printf '{"secondBrain":{"path":"~/wiki"}}' > "$h/conf/conductor.json"
  printf '%s' "$h"
}
_el_cfg() { printf '{"dir":"%s"}' "$2" > "$1"; }   # $1 설정 파일 · $2 dir 값
_el_snap() { (cd "$1" && find . | LC_ALL=C sort); }   # 폴더 안 목록 — 세컨드브레인에 새로 생긴 것이 있는지 본다

# ── 정상: 설정 없음 → 기본 폴더 (AC-1) ──
_el_h="$_el_d/h-default"; mkdir -p "$_el_h"
_el_run "$_el_h" "" "$_el_d/none.json" new demo
_el_want="$(_el_def "$_el_h")/$_el_day-demo.html"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ] && [ -d "$(_el_def "$_el_h")" ] && [ ! -e "$_el_want" ]; then
  ok "learn_new_default_dir — 설정 없음 → 기본 폴더 안 날짜-slug.html, 폴더만 만든다"
else bad "learn_new_default_dir" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# ── 세컨드브레인 막기 (AC-2) ──
# ① 설정 폴더가 세컨드브레인 안
_el_h="$(_el_home h-sb)"; _el_cfg "$_el_h/conf/learn.json" "~/wiki/learn"; _el_before="$(_el_snap "$_el_h/wiki")"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" new demo
_el_want="$(_el_def "$_el_h")/$_el_day-demo.html"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ] && [ -n "$_el_err" ] && [ "$(_el_snap "$_el_h/wiki")" = "$_el_before" ]; then
  ok "learn_second_brain_blocked — ~/wiki/learn → 기본 폴더 + 이유 한 줄, 세컨드브레인에 아무것도 안 생김"
else bad "learn_second_brain_blocked" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err] wiki=[$(_el_snap "$_el_h/wiki" | tr '\n' ' ')]"; fi

# ② 세컨드브레인을 가리키는 심볼릭 링크 안
_el_h="$(_el_home h-link)"; ln -s "$_el_h/wiki" "$_el_h/link"; _el_cfg "$_el_h/conf/learn.json" "$_el_h/link/learn"; _el_before="$(_el_snap "$_el_h/wiki")"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" new demo
_el_want="$(_el_def "$_el_h")/$_el_day-demo.html"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ] && [ -n "$_el_err" ] && [ "$(_el_snap "$_el_h/wiki")" = "$_el_before" ]; then
  ok "learn_second_brain_symlink_blocked — 링크를 풀어 세컨드브레인 안이면 기본 폴더"
else bad "learn_second_brain_symlink_blocked" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err] wiki=[$(_el_snap "$_el_h/wiki" | tr '\n' ' ')]"; fi

# ③ 글자 앞부분만 같은 폴더(~/wiki2)는 막지 않는다
_el_h="$(_el_home h-prefix)"; _el_cfg "$_el_h/conf/learn.json" "~/wiki2/learn"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" new demo
_el_want="$_el_h/wiki2/learn/$_el_day-demo.html"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_second_brain_prefix_allowed — ~/wiki2/learn 은 세컨드브레인 밖 → 설정 폴더"
else bad "learn_second_brain_prefix_allowed" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# 틀린 문항 모드도 같은 막기를 거친다
_el_h="$(_el_home h-wrong-sb)"; _el_cfg "$_el_h/conf/learn.json" "~/wiki/learn"
mkdir -p "$(_el_def "$_el_h")"; printf 'html\n' > "$(_el_def "$_el_h")/2026-12-01-x.html"; _el_before="$(_el_snap "$_el_h/wiki")"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" wrong 2026-12-01-x.html
_el_want="$(_el_def "$_el_h")/2026-12-01-x.wrong.md"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ] && [ -n "$_el_err" ] && [ "$(_el_snap "$_el_h/wiki")" = "$_el_before" ]; then
  ok "learn_wrong_second_brain_blocked — 틀린 문항 모드도 세컨드브레인 대신 기본 폴더"
else bad "learn_wrong_second_brain_blocked" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err] wiki=[$(_el_snap "$_el_h/wiki" | tr '\n' ' ')]"; fi

# 경로 문자가 든 이름은 거부한다 — 저장 폴더 밖(세컨드브레인 포함)에 쓰는 길
_el_h="$(_el_home h-slug)"; _el_cfg "$_el_h/conf/learn.json" "$_el_h/out"; mkdir -p "$_el_h/out"; _el_before="$(_el_snap "$_el_h")"
_el_bad=""
for _el_a in "new ../wiki/x" "new a/b" "wrong ../wiki/note.html"; do
  # shellcheck disable=SC2086
  _el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" $_el_a
  { [ "$_el_rc" = 2 ] && [ -z "$_el_out" ]; } || _el_bad="$_el_bad [$_el_a rc=$_el_rc out=$_el_out]"
done
# 대조: 같은 자리의 바른 이름은 통과한다(스크립트가 없어 종료 2 인 것과 가른다)
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" new fine
[ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_h/out/$_el_day-fine.html" ] || _el_bad="$_el_bad [대조 new fine rc=$_el_rc out=$_el_out err=$_el_err]"
if [ -z "$_el_bad" ] && [ "$(_el_snap "$_el_h")" = "$_el_before" ]; then
  ok "learn_slug_path_rejected — / · .. 가 든 slug · 파일 이름은 종료 2, 아무것도 안 생김"
else bad "learn_slug_path_rejected" "$_el_bad now=[$(_el_snap "$_el_h" | tr '\n' ' ')]"; fi

# ── 덮어쓰기 막기 (AC-3) ──
_el_h="$(_el_home h-over)"; _el_o="$_el_h/out"; _el_cfg "$_el_h/conf/learn.json" "$_el_o"; mkdir -p "$_el_o"
_el_x="$_el_day-demo"
printf 'old-html\n' > "$_el_o/$_el_x.html"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" new demo
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_o/$_el_x-2.html" ] && [ "$(cat "$_el_o/$_el_x.html")" = "old-html" ]; then
  ok "learn_new_no_overwrite — 같은 이름 HTML 이 있으면 X-2.html, 있던 내용 그대로"
else bad "learn_new_no_overwrite" "rc=$_el_rc out=[$_el_out] err=[$_el_err]"; fi

printf 'old-wrong\n' > "$_el_o/$_el_x.wrong.md"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" wrong "$_el_x.html"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_o/$_el_x.wrong-2.md" ] && [ "$(cat "$_el_o/$_el_x.wrong.md")" = "old-wrong" ]; then
  ok "learn_wrong_no_overwrite — X.wrong.md 가 있으면 X.wrong-2.md, 있던 내용 그대로"
else bad "learn_wrong_no_overwrite" "rc=$_el_rc out=[$_el_out] err=[$_el_err]"; fi

printf 'old-html-2\n' > "$_el_o/$_el_x-2.html"; printf 'old-wrong-2\n' > "$_el_o/$_el_x-2.wrong.md"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" wrong "$_el_x.html"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_o/$_el_x.wrong-2.md" ] \
  && [ "$(cat "$_el_o/$_el_x-2.wrong.md")" = "old-wrong-2" ] && [ "$(cat "$_el_o/$_el_x.wrong.md")" = "old-wrong" ]; then
  ok "learn_wrong_suffix_no_clash — X-2.html 의 짝(X-2.wrong.md)과 겹치지 않는 X.wrong-2.md"
else bad "learn_wrong_suffix_no_clash" "rc=$_el_rc out=[$_el_out] err=[$_el_err]"; fi

# ── 목록은 학습용 이름 꼴만 — 세컨드브레인 세션이 목록에 나온 파일만 옮기고 뺀다 ──
_el_h="$(_el_home h-list)"; _el_o="$_el_h/out"; _el_cfg "$_el_h/conf/learn.json" "$_el_o"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" list
_el_empty="rc=$_el_rc out=[$_el_out]"
mkdir -p "$_el_o"
for _el_f in 2026-12-01-a.html 2026-12-01-a.wrong.md 2026-12-01-a.wrong-2.md notes.md random.html 2026-12-01-b.txt; do
  printf 'x\n' > "$_el_o/$_el_f"
done
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" list
_el_want="$(printf '%s\n' "$_el_o/2026-12-01-a.html" "$_el_o/2026-12-01-a.wrong-2.md" "$_el_o/2026-12-01-a.wrong.md" | LC_ALL=C sort)"
if [ "$_el_empty" = "rc=0 out=[]" ] && [ "$_el_rc" = 0 ] && [ "$(printf '%s\n' "$_el_out" | LC_ALL=C sort)" = "$_el_want" ]; then
  ok "learn_list_only_learning_files — 폴더 없음은 빈 목록, 있으면 학습용 이름 꼴 셋만"
else bad "learn_list_only_learning_files" "없을 때 $_el_empty / rc=$_el_rc out=[$_el_out] err=[$_el_err]"; fi

# ── REVIEW 1회차: 세컨드브레인 막기의 빈 갈래 ──
_el_same() { python3 -c 'import os,sys
try: print(os.path.samefile(sys.argv[1], sys.argv[2]))
except OSError: print(False)' "$1" "$2"; }
# 대소문자 · 한글 자모 표기만 다른 이름. macOS(APFS)는 같은 폴더로 보고 Linux 는 다른 폴더다 — 같은 폴더일 때만 막혀야 한다
_el_bad=""
_el_h="$(_el_home h-case)"; _el_cfg "$_el_h/conf/learn.json" "$_el_h/WIKI/learn"; _el_before="$(_el_snap "$_el_h/wiki")"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" new demo
if [ "$(_el_same "$_el_h/WIKI" "$_el_h/wiki")" = True ]; then
  { [ "$_el_rc" = 0 ] && [ "$_el_out" = "$(_el_def "$_el_h")/$_el_day-demo.html" ] && [ -n "$_el_err" ] && [ "$(_el_snap "$_el_h/wiki")" = "$_el_before" ]; } \
    || _el_bad="$_el_bad [대소문자 · 같은 폴더 rc=$_el_rc out=$_el_out wiki=$(_el_snap "$_el_h/wiki" | tr '\n' ' ')]"
else
  { [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_h/WIKI/learn/$_el_day-demo.html" ]; } || _el_bad="$_el_bad [대소문자 · 다른 폴더 rc=$_el_rc out=$_el_out]"
fi
_el_nfc="$(printf '\353\205\270\355\212\270')"   # 「노트」 NFC
_el_nfd="$(python3 -c 'import unicodedata,sys; sys.stdout.write(unicodedata.normalize("NFD", sys.argv[1]))' "$_el_nfc")"
_el_h="$_el_d/h-nfd"; mkdir -p "$_el_h/$_el_nfc" "$_el_h/conf"; printf 'keep\n' > "$_el_h/$_el_nfc/note.md"
printf '{"secondBrain":{"path":"~/%s"}}' "$_el_nfc" > "$_el_h/conf/conductor.json"
_el_cfg "$_el_h/conf/learn.json" "$_el_h/$_el_nfd/learn"; _el_before="$(_el_snap "$_el_h/$_el_nfc")"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" new demo
if [ "$(_el_same "$_el_h/$_el_nfd" "$_el_h/$_el_nfc")" = True ]; then
  { [ "$_el_rc" = 0 ] && [ "$_el_out" = "$(_el_def "$_el_h")/$_el_day-demo.html" ] && [ -n "$_el_err" ] && [ "$(_el_snap "$_el_h/$_el_nfc")" = "$_el_before" ]; } \
    || _el_bad="$_el_bad [자모 표기 · 같은 폴더 rc=$_el_rc out=$_el_out]"
else
  { [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_h/$_el_nfd/learn/$_el_day-demo.html" ]; } || _el_bad="$_el_bad [자모 표기 · 다른 폴더 rc=$_el_rc out=$_el_out]"
fi
if [ -z "$_el_bad" ]; then
  ok "learn_second_brain_samefile_blocked — 대소문자 · 자모 표기만 다른 이름이 같은 폴더면 기본 폴더, 세컨드브레인에 아무것도 안 생김"
else bad "learn_second_brain_samefile_blocked" "$_el_bad err=[$_el_err]"; fi

# secondBrain.path 자체가 링크 — 링크를 풀어 비교한다
_el_h="$_el_d/h-sblink"; mkdir -p "$_el_h/real-vault" "$_el_h/conf"; printf 'keep\n' > "$_el_h/real-vault/note.md"; ln -s "$_el_h/real-vault" "$_el_h/vault"
printf '{"secondBrain":{"path":"~/vault"}}' > "$_el_h/conf/conductor.json"
_el_cfg "$_el_h/conf/learn.json" "$_el_h/real-vault/learn"; _el_before="$(_el_snap "$_el_h/real-vault")"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" new demo
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$(_el_def "$_el_h")/$_el_day-demo.html" ] && [ -n "$_el_err" ] && [ "$(_el_snap "$_el_h/real-vault")" = "$_el_before" ]; then
  ok "learn_second_brain_root_symlink_blocked — 세컨드브레인 경로가 링크여도 그 실제 폴더 안이면 기본 폴더"
else bad "learn_second_brain_root_symlink_blocked" "rc=$_el_rc out=[$_el_out] err=[$_el_err]"; fi

# 기본 폴더까지 세컨드브레인 안 → 경로 없이 종료 1, 아무것도 안 만든다
_el_h="$_el_d/h-home-sb"; mkdir -p "$_el_h/conf"; printf '{"secondBrain":{"path":"~"}}' > "$_el_h/conf/conductor.json"
_el_run "$_el_h" "" "$_el_h/conf/conductor.json" new demo
if [ "$_el_rc" = 1 ] && [ -z "$_el_out" ] && [ ! -e "$_el_h/.local" ]; then
  ok "learn_default_in_second_brain_exit1 — 기본 폴더도 세컨드브레인 안이면 종료 1, 폴더도 안 만듦"
else bad "learn_default_in_second_brain_exit1" "rc=$_el_rc out=[$_el_out] err=[$_el_err]"; fi

# 이름 자리의 끊긴 링크는 빈 이름이 아니다 — 따라가 쓰면 링크 대상(세컨드브레인)에 파일이 생긴다
_el_h="$(_el_home h-dangle)"; _el_o="$_el_h/out"; _el_cfg "$_el_h/conf/learn.json" "$_el_o"; mkdir -p "$_el_o"
ln -s "$_el_h/wiki/moved.html" "$_el_o/$_el_day-demo.html"; ln -s "$_el_h/wiki/moved.md" "$_el_o/2026-12-01-x.wrong.md"; printf 'x\n' > "$_el_o/2026-12-01-x.html"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" new demo
_el_new="rc=$_el_rc out=$_el_out"
_el_run "$_el_h" "$_el_h/conf/learn.json" "$_el_h/conf/conductor.json" wrong 2026-12-01-x.html
if [ "$_el_new" = "rc=0 out=$_el_o/$_el_day-demo-2.html" ] && [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_o/2026-12-01-x.wrong-2.md" ]; then
  ok "learn_dangling_link_not_free — 끊긴 링크가 있는 이름은 건너뛴다(new · wrong 둘 다)"
else bad "learn_dangling_link_not_free" "new [$_el_new] wrong [rc=$_el_rc out=$_el_out]"; fi

# ── 복습 후보: 3일 전 퀴즈 든 학습용 HTML · 이름 순 마지막 틀린 목록 (elq AC-11, 「필요한 테스트」 3 정상 작동 하나) ──
_el_h="$_el_d/h-review"; _el_o="$_el_h/out"; mkdir -p "$_el_o"; _el_cfg "$_el_h/learn.json" "$_el_o"
_el_d3="$(python3 -c 'import datetime;print(datetime.date.today()-datetime.timedelta(days=3))')"
_el_d7="$(python3 -c 'import datetime;print(datetime.date.today()-datetime.timedelta(days=7))')"
printf '<div class="q" data-n="1"></div>\n' > "$_el_o/$_el_day-today.html"
printf '<div class="q" data-n="1"></div>\n' > "$_el_o/$_el_d3-quiz.html"
printf '<p>퀴즈 없음</p>\n' > "$_el_o/$_el_d3-noquiz.html"
printf '<div class="q" data-n="1"></div>\n' > "$_el_o/$_el_d7-quiz.html"
printf '# 틀린 문항\n' > "$_el_o/2000-01-01-old.wrong.md"
printf '# 틀린 문항\n' > "$_el_o/$_el_d3-quiz.wrong.md"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review
_el_want="$(printf 'past\t%s\nwrong\t%s' "$_el_o/$_el_d3-quiz.html" "$_el_o/$_el_d3-quiz.wrong.md")"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_review_picks_3day_and_wrong — 3일 전 퀴즈 든 HTML 과 이름 순 마지막 틀린 목록, 종료 0"
else bad "learn_review_picks_3day_and_wrong" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# 복습 후보는 저장 폴더 안 링크를 건너뛴다 — 따라가면 링크 대상(세컨드브레인) 글을 읽어 문항으로 옮긴다 (elq 리뷰 🟡, 「필요한 테스트」 볼트 약속)
_el_h="$_el_d/h-review-link"; _el_o="$_el_h/out"; mkdir -p "$_el_o" "$_el_h/vault"; _el_cfg "$_el_h/learn.json" "$_el_o"
printf '<div class="q" data-n="1"></div>\n' > "$_el_h/vault/note.html"; printf '# 볼트\n' > "$_el_h/vault/note.md"
ln -s "$_el_h/vault/note.html" "$_el_o/$_el_d3-a-link.html"
printf '<div class="q" data-n="1"></div>\n' > "$_el_o/$_el_d3-b-real.html"
printf 'x\n' > "$_el_o/$_el_d3-a-link.solved.md"; printf 'x\n' > "$_el_o/$_el_d3-b-real.solved.md"   # 둘 다 푼 학습이다 — 링크만 빠지는지 본다(ADR-060)
printf '# 틀린 문항\n' > "$_el_o/2000-01-01-a.wrong.md"
ln -s "$_el_h/vault/note.md" "$_el_o/2999-01-01-z.wrong.md"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review
_el_want="$(printf 'past\t%s\nwrong\t%s' "$_el_o/$_el_d3-b-real.html" "$_el_o/2000-01-01-a.wrong.md")"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_review_skips_symlink — 저장 폴더 안 링크(HTML · 틀린 목록)는 복습 후보에서 뺀다"
else bad "learn_review_skips_symlink" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# 틀린 목록의 짝 원본 HTML 이 링크면 그 목록도 뺀다 — 세션이 원본을 찾아 읽을 때 링크를 따라간다 (elq 리뷰 2회차 🟡, 「필요한 테스트」 볼트 약속)
_el_h="$_el_d/h-review-pairlink"; _el_o="$_el_h/out"; mkdir -p "$_el_o" "$_el_h/vault"; _el_cfg "$_el_h/learn.json" "$_el_o"
printf '<div class="q" data-n="1"></div>\n' > "$_el_h/vault/note.html"
ln -s "$_el_h/vault/note.html" "$_el_o/2999-01-01-z.html"
printf '# 틀린 문항\n' > "$_el_o/2999-01-01-z.wrong-2.md"
printf '# 틀린 문항\n' > "$_el_o/2000-01-01-a.wrong.md"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review
_el_want="$(printf 'wrong\t%s' "$_el_o/2000-01-01-a.wrong.md")"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_review_skips_wrong_with_linked_html — 짝 원본 HTML 이 링크인 틀린 목록은 복습 후보에서 뺀다"
else bad "learn_review_skips_wrong_with_linked_html" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# ── elq 후속 (docs/elq2-2026-12-10 AC-1~3) ──
# wrong: 저장 폴더의 HTML 이 링크면 목록 경로를 내지 않는다 — 결과 줄을 받은 세션이 그 HTML(세컨드브레인 글)을 읽는다 (「필요한 테스트」 볼트 약속)
_el_h="$_el_d/h-wrong-link"; _el_o="$_el_h/out"; mkdir -p "$_el_o" "$_el_h/vault"; _el_cfg "$_el_h/learn.json" "$_el_o"
printf '<div class="q" data-n="1"></div>\n' > "$_el_h/vault/note.html"
ln -s "$_el_h/vault/note.html" "$_el_o/2026-12-05-x.html"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" wrong 2026-12-05-x.html
if [ "$_el_rc" = 1 ] && [ -z "$_el_out" ] && [ -n "$_el_err" ]; then
  ok "learn_wrong_rejects_symlink_html — 링크인 HTML 에는 틀린 목록 경로를 내지 않고 종료 1"
else bad "learn_wrong_rejects_symlink_html" "rc=$_el_rc out=[$_el_out] err=[$_el_err]"; fi

# review: 같은 HTML 의 틀린 목록은 번호가 큰 것이 최근이다(wrong 이 -2, -3 … 으로 새로 만든다)
_el_h="$_el_d/h-review-suffix"; _el_o="$_el_h/out"; mkdir -p "$_el_o"; _el_cfg "$_el_h/learn.json" "$_el_o"
printf '# 1\n' > "$_el_o/2026-12-01-x.wrong.md"; printf '# 2\n' > "$_el_o/2026-12-01-x.wrong-2.md"
printf '# 9\n' > "$_el_o/2026-12-01-x.wrong-9.md"; printf '# 10\n' > "$_el_o/2026-12-01-x.wrong-10.md"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review
_el_want="$(printf 'wrong\t%s' "$_el_o/2026-12-01-x.wrong-10.md")"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_review_picks_latest_wrong_suffix — 같은 HTML 의 틀린 목록 중 번호가 가장 큰 것"
else bad "learn_review_picks_latest_wrong_suffix" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# review: 번호 없는 틀린 목록(.wrong.md)도 짝 원본 HTML 이 링크면 뺀다 — 첫 틀린 목록은 늘 이 꼴이다
_el_h="$_el_d/h-review-plainlink"; _el_o="$_el_h/out"; mkdir -p "$_el_o" "$_el_h/vault"; _el_cfg "$_el_h/learn.json" "$_el_o"
printf '<div class="q" data-n="1"></div>\n' > "$_el_h/vault/note.html"
ln -s "$_el_h/vault/note.html" "$_el_o/2999-01-01-z.html"
printf '# 틀린 문항\n' > "$_el_o/2999-01-01-z.wrong.md"
printf '# 틀린 문항\n' > "$_el_o/2000-01-01-a.wrong.md"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review
_el_want="$(printf 'wrong\t%s' "$_el_o/2000-01-01-a.wrong.md")"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_review_skips_plain_wrong_with_linked_html — 번호 없는 틀린 목록도 짝 원본이 링크면 뺀다"
else bad "learn_review_skips_plain_wrong_with_linked_html" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# ── elr: 복습 「틀렸던 문항」은 같은 갈래 학습용의 틀린 목록에서만 (「필요한 테스트」 (바) 실제로 겪은 문제) ──
# 2026-12-10: 폴더의 틀린 목록이 갈래가 다른 한 장뿐이라 그날 학습용 네 장 모두 같은 엉뚱한 문항이 나왔다.
# 갈래는 짝 HTML 의 <body data-area> 값이다. FE · BE · infra · 제품 · UX 만 짝을 맺는다(기타 · 값 없음은 맺지 않는다).
_el_h="$_el_d/h-review-area"; _el_o="$_el_h/out"; mkdir -p "$_el_o"; _el_cfg "$_el_h/learn.json" "$_el_o"
printf '<body data-file="x"><div class="q" data-n="1"></div>\n' > "$_el_o/2000-01-01-noarea.html"; printf '# 틀린 문항\n' > "$_el_o/2000-01-01-noarea.wrong.md"
printf '<body data-file="x" data-area="FE"><div class="q" data-n="1"></div>\n' > "$_el_o/2000-01-02-fe.html"; printf '# 틀린 문항\n' > "$_el_o/2000-01-02-fe.wrong.md"
printf '<body data-file="x" data-area="BE"><div class="q" data-n="1"></div>\n' > "$_el_o/2000-01-03-be.html"; printf '# 틀린 문항\n' > "$_el_o/2000-01-03-be.wrong.md"
printf '<body data-file="x" data-area="기타"><div class="q" data-n="1"></div>\n' > "$_el_o/2000-01-04-harness.html"; printf '# 틀린 문항\n' > "$_el_o/2000-01-04-harness.wrong.md"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review FE
_el_want="$(printf 'wrong\t%s' "$_el_o/2000-01-02-fe.wrong.md")"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_review_area_same_only — review FE 는 더 최근인 BE · 기타 · 갈래 없는 목록을 두고 FE 짝 목록만 낸다"
else bad "learn_review_area_same_only" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# 같은 갈래 목록이 없으면 wrong 줄을 내지 않는다(아무 목록이나 가져오지 않는다). 기타는 기타끼리도 맺지 않는다
_el_bad=""
for _el_a in UX 기타; do
  _el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review "$_el_a"
  { [ "$_el_rc" = 0 ] && ! printf '%s\n' "$_el_out" | grep -q '^wrong'; } || _el_bad="$_el_bad [$_el_a rc=$_el_rc out=$_el_out err=$_el_err]"
done
if [ -z "$_el_bad" ]; then
  ok "learn_review_area_none_no_wrong — 같은 갈래 목록이 없는 UX · 하네스용 기타는 wrong 줄 없이 종료 0"
else bad "learn_review_area_none_no_wrong" "$_el_bad"; fi

# ── wrv: 주간 복습(data-area="복습")의 틀린 목록은 주간끼리만 짝을 맺고, 기존 갈래 · 갈래 없는 review 는 그대로다 (ADR-058 결정 6, AC-11) ──
# 「필요한 테스트」 (바): 2026-12-10 갈래가 다른 틀린 목록이 학습용 복습에 끌려온 문제가 「복습」 값으로 다시 생기지 않게 한다.
_el_h="$_el_d/h-review-bokseup"; _el_o="$_el_h/out"; mkdir -p "$_el_o"; _el_cfg "$_el_h/learn.json" "$_el_o"
printf '<body data-file="x" data-area="FE"><div class="q" data-n="1"></div>\n' > "$_el_o/2000-01-02-fe.html"; printf '# 틀린 문항\n' > "$_el_o/2000-01-02-fe.wrong.md"
printf '<body data-file="x" data-area="복습" data-form="weekly"><div class="q" data-n="1"></div>\n' > "$_el_o/2000-01-03-weekly-review-2000-w01.html"; printf '# 틀린 문항\n' > "$_el_o/2000-01-03-weekly-review-2000-w01.wrong.md"
printf '<body data-file="x" data-area="기타"><div class="q" data-n="1"></div>\n' > "$_el_o/2000-01-01-harness.html"; printf '# 틀린 문항\n' > "$_el_o/2000-01-01-harness.wrong.md"

_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review 복습
_el_want="$(printf 'wrong\t%s' "$_el_o/2000-01-03-weekly-review-2000-w01.wrong.md")"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_path_review_bokseup_pairs_only_bokseup — review 복습 은 복습 HTML 의 틀린 목록만 낸다"
else bad "learn_path_review_bokseup_pairs_only_bokseup" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review FE
_el_want="$(printf 'wrong\t%s' "$_el_o/2000-01-02-fe.wrong.md")"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_path_review_fe_ignores_bokseup — review FE 는 더 최근인 복습 목록을 두고 FE 짝 목록만 낸다"
else bad "learn_path_review_fe_ignores_bokseup" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# 갈래 없는 review 는 갈래를 가리지 않는 지금 규칙(짝 HTML 이름 순 마지막) 그대로다
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review
_el_want="$(printf 'wrong\t%s' "$_el_o/2000-01-03-weekly-review-2000-w01.wrong.md")"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_path_review_no_area_unchanged — 갈래 없는 review 는 지금처럼 이름 순 마지막 틀린 목록"
else bad "learn_path_review_no_area_unchanged" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# ── rvp: 복습 past 는 푼(풀이 기록 · 틀린 목록이 있는) 같은 갈래 학습만 (ADR-060, 「필요한 테스트」 (바) 실제로 겪은 문제) ──
# 2026-12-14: 만들기만 하고 안 푼 학습용이 past 로 나와 그날 복습 1번에 들어갔다. 같은 review BE 에 FE 파일도 섞였다.
_el_h="$_el_d/h-review-solved"; _el_o="$_el_h/out"; mkdir -p "$_el_o"; _el_cfg "$_el_h/learn.json" "$_el_o"
printf '<div class="q" data-n="1"></div>\n' > "$_el_o/$_el_d3-a-solved.html"; printf 'explain 학습용 결과 · x · 1/1\n' > "$_el_o/$_el_d3-a-solved.solved.md"
printf '<div class="q" data-n="1"></div>\n' > "$_el_o/$_el_d3-b-unsolved.html"
printf '<div class="q" data-n="1"></div>\n' > "$_el_o/$_el_d7-c-solved.html"; printf 'x\n' > "$_el_o/$_el_d7-c-solved.solved.md"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review
_el_want="$(printf 'past\t%s' "$_el_o/$_el_d3-a-solved.html")"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_review_past_needs_solved — 3일 전 안 푼 HTML 은 past 가 아니고, 풀이 기록은 wrong 줄로 나오지 않는다"
else bad "learn_review_past_needs_solved" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# 3일 전 후보가 모두 안 푼 것이면 7일 전 푼 학습으로 넘어간다. 번호 붙은 풀이 기록(.solved-2.md)도 흔적이다
_el_h="$_el_d/h-review-fall"; _el_o="$_el_h/out"; mkdir -p "$_el_o"; _el_cfg "$_el_h/learn.json" "$_el_o"
printf '<div class="q" data-n="1"></div>\n' > "$_el_o/$_el_d3-a-unsolved.html"
printf '<div class="q" data-n="1"></div>\n' > "$_el_o/$_el_d7-b.html"; printf 'x\n' > "$_el_o/$_el_d7-b.solved-2.md"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review
_el_want="$(printf 'past\t%s' "$_el_o/$_el_d7-b.html")"
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_want" ]; then
  ok "learn_review_past_falls_to_7day_when_3day_unsolved — 3일 전이 다 안 풀었으면 7일 전 푼 HTML"
else bad "learn_review_past_falls_to_7day_when_3day_unsolved" "rc=$_el_rc out=[$_el_out] want=[$_el_want] err=[$_el_err]"; fi

# 갈래를 주면 past 도 같은 data-area 만. 기타는 past 도 맺지 않는다(wrong 과 같은 규칙)
_el_h="$_el_d/h-review-past-area"; _el_o="$_el_h/out"; mkdir -p "$_el_o"; _el_cfg "$_el_h/learn.json" "$_el_o"
for _el_x in BE:be FE:fe 기타:etc; do
  printf '<body data-file="x" data-area="%s"><div class="q" data-n="1"></div>\n' "${_el_x%%:*}" > "$_el_o/$_el_d3-${_el_x#*:}.html"
  printf 'x\n' > "$_el_o/$_el_d3-${_el_x#*:}.solved.md"
done
printf '<body data-file="x"><div class="q" data-n="1"></div>\n' > "$_el_o/$_el_d3-noarea.html"; printf 'x\n' > "$_el_o/$_el_d3-noarea.solved.md"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review BE
_el_be="rc=$_el_rc out=[$_el_out] err=[$_el_err]"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" review 기타
_el_etc="rc=$_el_rc out=[$_el_out] err=[$_el_err]"
_el_want="$(printf 'past\t%s' "$_el_o/$_el_d3-be.html")"
if [ "$_el_be" = "rc=0 out=[$_el_want] err=[]" ] && [ "$_el_etc" = "rc=0 out=[] err=[]" ]; then
  ok "learn_review_past_area_same_only — review BE 의 past 는 BE 만, review 기타 는 past 없음"
else bad "learn_review_past_area_same_only" "BE $_el_be / 기타 $_el_etc / want=[$_el_want]"; fi

# ── rvp: 풀이 기록 경로 — 덮어쓰기 막기(「필요한 테스트」 (나) 파일을 잃는 문제) ──
_el_h="$_el_d/h-solved"; _el_o="$_el_h/out"; mkdir -p "$_el_o"; _el_cfg "$_el_h/learn.json" "$_el_o"
printf '<div class="q" data-n="1"></div>\n' > "$_el_o/2026-12-05-x.html"; printf 'old-solved\n' > "$_el_o/2026-12-05-x.solved.md"
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" solved 2026-12-05-x.html
if [ "$_el_rc" = 0 ] && [ "$_el_out" = "$_el_o/2026-12-05-x.solved-2.md" ] && [ "$(cat "$_el_o/2026-12-05-x.solved.md")" = "old-solved" ] \
  && [ ! -e "$_el_o/2026-12-05-x.solved-2.md" ]; then
  ok "learn_solved_no_overwrite — X.solved.md 가 있으면 X.solved-2.md 경로만 내고, 있던 내용 그대로"
else bad "learn_solved_no_overwrite" "rc=$_el_rc out=[$_el_out] err=[$_el_err]"; fi

# ── rvp: 목록에 풀이 기록도 — 세컨드브레인 세션이 HTML · 틀린 목록 · 풀이 기록을 한 묶음으로 옮긴다(ADR-060 결정 2) ──
_el_h="$_el_d/h-list-solved"; _el_o="$_el_h/out"; mkdir -p "$_el_o"; _el_cfg "$_el_h/learn.json" "$_el_o"
for _el_f in 2026-12-01-a.html 2026-12-01-a.solved.md 2026-12-01-a.wrong.md; do printf 'x\n' > "$_el_o/$_el_f"; done
_el_run "$_el_h" "$_el_h/learn.json" "$_el_d/none.json" list
_el_want="$(printf '%s\n' "$_el_o/2026-12-01-a.html" "$_el_o/2026-12-01-a.solved.md" "$_el_o/2026-12-01-a.wrong.md" | LC_ALL=C sort)"
if [ "$_el_rc" = 0 ] && [ "$(printf '%s\n' "$_el_out" | LC_ALL=C sort)" = "$_el_want" ]; then
  ok "learn_list_includes_solved — list 는 HTML · 풀이 기록 · 틀린 목록 셋을 낸다"
else bad "learn_list_includes_solved" "rc=$_el_rc out=[$_el_out] err=[$_el_err]"; fi

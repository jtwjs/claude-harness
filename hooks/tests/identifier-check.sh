# 내보내기 전 식별자 검사(ADR-061) — identifier-check.sh 훅. test.sh 가 source 한다.
# 낱말은 지어낸 것(zorblat · 퀠빈)만 쓴다. HOME · 목록 파일 · 훅 기록은 전부 $TMP 안 가짜다 — 실제 ~/.claude 를 읽지 않는다.
# push 는 하지 않는다: 훅에 명령 글자만 넣고 종료 코드 · stderr 를 본다. 원격은 임시 bare 레포다.
printf '\n[identifier-check] 내보내기 전 식별자 검사 — push 출구 · 목록 파일 · 훅 등록\n'
_ic_d="$TMP/_ic_"; rm -rf "$_ic_d"; mkdir -p "$_ic_d/Users/qelvin" "$_ic_d/elsewhere"
_ic_home="$_ic_d/Users/qelvin"          # 가짜 HOME — 홈 경로 검사가 찾는 글자
_ic_list="$_ic_d/words.txt"             # 기본 목록: 2째 줄이 zorblat
printf '# 지어낸 낱말\nzorblat\n' > "$_ic_list"
_ic_clist="$_ic_d/comment-only.txt"     # 주석뿐인 목록
printf '# 비었음\n\n' > "$_ic_clist"

_ic_git() { git -c user.email=t@t -c user.name=t "$@"; }
_ic_mkrepo() { # $1 이름 → 레포 경로. bare 원격 origin 에 첫 커밋(a.txt)을 밀어 둔다. $2 가 있으면 a.txt 내용
  local r="$_ic_d/$1"; rm -rf "$r" "$r.git"
  git init -q --bare "$r.git" && git init -q "$r"
  (cd "$r" && git remote add origin "$r.git" && printf '%s\n' "${2:-base}" > a.txt && git add a.txt \
    && _ic_git commit -q -m base && git push -q origin HEAD:refs/heads/main 2>/dev/null && git fetch -q origin) >/dev/null 2>&1
  printf '%s' "$r"
}
_ic_commit() { # $1 레포 $2 파일 $3 내용(printf %b) $4 메시지
  (cd "$1" && mkdir -p "$(dirname "$2")" && printf '%b' "$3" > "$2" && git add -A && _ic_git commit -q -m "$4") >/dev/null 2>&1
}
_ic_input() { # $1 명령 $2 cwd → 훅 입력 JSON(Claude Code PreToolUse 꼴)
  python3 -c 'import json,sys; print(json.dumps({"session_id":"00000000-0000-0000-0000-000000000000","hook_event_name":"PreToolUse","tool_name":"Bash","cwd":sys.argv[2],"tool_input":{"command":sys.argv[1],"description":"x"}}))' "$1" "$2"
}
_ic_run() { # $1 경우 $2 명령 $3 cwd [$4 목록 경로] → 종료 코드. stderr 는 $_ic_d/<경우>.err
  local list="${4:-$_ic_list}"
  # 입력은 파일로 넘긴다 — 훅이 표준 입력을 안 읽고 끝나면 파이프의 쓰는 쪽이 깨져 pipefail 아래 종료 코드가 바뀐다
  _ic_input "$2" "$3" > "$_ic_d/$1.in"
  (cd "$3" && env HOME="$_ic_home" CLAUDE_PRIVATE_WORDS="$list" \
    CLAUDE_HARNESS_HOOK_LOG="$_ic_d/hook-log.tsv" GIT_CEILING_DIRECTORIES="$_ic_d" \
    bash "$HOOKS/identifier-check.sh" <"$_ic_d/$1.in" >"$_ic_d/$1.out" 2>"$_ic_d/$1.err"); echo $?
}
_ic_has() { grep -qF -- "$2" "$_ic_d/$1.err"; }   # $1 경우 $2 글자
_ic_errline() { head -c 300 "$_ic_d/$1.err" | LC_ALL=C tr '\n' ' '; }   # 300바이트에서 잘린 한글이 tr 오류를 내지 않게

# ── 빈 값 · 경계 ──
r=$(_ic_mkrepo missing); _ic_commit "$r" docs/a.md "zorblat\n$_ic_home/x\n" "add"
c=$(_ic_run missing 'git push' "$r" "$_ic_d/no-such-list.txt")
[ "$c" = 0 ] && [ ! -s "$_ic_d/missing.err" ] \
  && ok "idc-list-missing-pass — 목록 파일이 없으면 낱말 · 홈 경로가 있어도 종료 0 · stderr 없음(AC-7)" \
  || bad "idc-list-missing-pass" "exit=$c err=[$(_ic_errline missing)]"

r=$(_ic_mkrepo homeonly); _ic_commit "$r" notes.txt "path: $_ic_home/project/x\n" "add path"
c=$(_ic_run homeonly 'git push origin HEAD' "$r" "$_ic_clist")
[ "$c" = 2 ] && _ic_has homeonly '홈 경로' \
  && ok "idc-list-comment-only-home — 목록이 주석뿐이어도 더한 줄의 홈 경로에 멈춘다(AC-6)" \
  || bad "idc-list-comment-only-home" "exit=$c err=[$(_ic_errline homeonly)]"

r=$(_ic_mkrepo homeprefix); _ic_commit "$r" notes.txt "path: ${_ic_home}x/other\n" "add other path"
c=$(_ic_run homeprefix 'git push' "$r" "$_ic_clist")
[ "$c" = 0 ] \
  && ok "idc-home-prefix-other-pass — 홈 경로 바로 뒤에 글자가 붙은 다른 경로는 통과" \
  || bad "idc-home-prefix-other-pass" "exit=$c err=[$(_ic_errline homeprefix)]"

r=$(_ic_mkrepo nothing)
c=$(_ic_run nothing 'git push' "$r")
[ "$c" = 0 ] \
  && ok "idc-push-nothing-new — push할 커밋이 없으면(전부 원격에 있음) 통과" \
  || bad "idc-push-nothing-new" "exit=$c err=[$(_ic_errline nothing)]"

# ── 비정상 입력 ──
mkdir -p "$_ic_d/locked"; printf 'zorblat\n' > "$_ic_d/locked/words.txt"; chmod 000 "$_ic_d/locked/words.txt"
r=$(_ic_mkrepo unreadable); _ic_commit "$r" a.txt "clean\n" "clean"
c=$(_ic_run unreadable 'git push' "$r" "$_ic_d/locked/words.txt")
chmod 600 "$_ic_d/locked/words.txt"
[ "$c" = 2 ] && _ic_has unreadable '목록 파일을 읽지 못했다' \
  && ok "idc-list-unreadable-block — 목록 파일을 읽지 못하면 종료 2(AC-9)" \
  || bad "idc-list-unreadable-block" "exit=$c err=[$(_ic_errline unreadable)]"

r=$(_ic_mkrepo notout); _ic_commit "$r" a.txt "zorblat\n" "zorblat"
c=$(_ic_run notout 'ls -la' "$r")
[ "$c" = 0 ] && [ ! -s "$_ic_d/notout.err" ] \
  && ok "idc-not-outbound-pass — 나가는 명령이 아니면 종료 0(AC-10)" \
  || bad "idc-not-outbound-pass" "exit=$c err=[$(_ic_errline notout)]"

c=$(_ic_run quoted 'echo "git push origin main"' "$r")
[ "$c" = 0 ] \
  && ok "idc-push-quoted-not-selected — 따옴표 안 「git push」 글자는 나가는 명령으로 고르지 않는다" \
  || bad "idc-push-quoted-not-selected" "exit=$c err=[$(_ic_errline quoted)]"

# ── 실패 경로(걸려야 하는 것) ──
r=$(_ic_mkrepo added); _ic_commit "$r" docs/a.md "first\nsecond\nhello zorblat world\n" "add doc"
_ic_sha=$(git -C "$r" rev-parse --short=7 HEAD)
c=$(_ic_run added 'git push -u origin HEAD' "$r"); _ic_added_code=$c
[ "$c" = 2 ] && _ic_has added "$_ic_sha" && _ic_has added 'docs/a.md:3' && _ic_has added '목록 2째 줄' \
  && ok "idc-push-added-line — 더한 줄의 낱말에 멈추고 커밋 · 파일:줄 · 목록 줄을 알린다(AC-1)" \
  || bad "idc-push-added-line" "exit=$c sha=$_ic_sha err=[$(_ic_errline added)]"

if grep -qi 'zorblat' "$_ic_d/added.err"; then
  bad "idc-push-no-word-in-stderr" "알림에 낱말 원문이 있다: [$(_ic_errline added)]"
else
  [ "$_ic_added_code" = 2 ] && [ -s "$_ic_d/added.err" ] && ok "idc-push-no-word-in-stderr — 알림에 낱말 원문이 없다(AC-12)" \
    || bad "idc-push-no-word-in-stderr" "멈추지 않았거나 알림이 비었다(exit=$_ic_added_code)"
fi

r=$(_ic_mkrepo addrm); _ic_commit "$r" b.txt "zorblat here\n" "add b"
_ic_sha=$(git -C "$r" rev-parse --short=7 HEAD); _ic_commit "$r" b.txt "clean here\n" "clean b"
c=$(_ic_run addrm 'git push' "$r")
[ "$c" = 2 ] && _ic_has addrm "$_ic_sha" \
  && ok "idc-push-added-then-removed — 앞 커밋이 더하고 뒤 커밋이 지운 낱말도 앞 커밋에서 걸린다(AC-2)" \
  || bad "idc-push-added-then-removed" "exit=$c sha=$_ic_sha err=[$(_ic_errline addrm)]"

r=$(_ic_mkrepo msg); _ic_commit "$r" c.txt "clean\n" "fix ZorBlat typo"
c=$(_ic_run msg 'git push' "$r")
[ "$c" = 2 ] && _ic_has msg '커밋 메시지' \
  && ok "idc-push-commit-message — 커밋 메시지에만 있는 낱말(대소문자 다름)에 멈춘다(AC-3)" \
  || bad "idc-push-commit-message" "exit=$c err=[$(_ic_errline msg)]"

r=$(_ic_mkrepo newpath); _ic_commit "$r" notes/zorblat-notes.txt "clean\n" "add notes"
c=$(_ic_run newpath 'git push' "$r")
[ "$c" = 2 ] && _ic_has newpath '파일 경로' \
  && ok "idc-push-new-path — 새 파일 경로의 낱말에 멈춘다" \
  || bad "idc-push-new-path" "exit=$c err=[$(_ic_errline newpath)]"

printf '# 한글 낱말\n%s\n' "$(python3 -c 'import unicodedata; print(unicodedata.normalize("NFC", "퀠빈"))')" > "$_ic_d/ko.txt"
r=$(_ic_mkrepo nfd); _ic_commit "$r" k.txt "$(python3 -c 'import unicodedata; print(unicodedata.normalize("NFD", "안녕 퀠빈님"))')\n" "add k"
c=$(_ic_run nfd 'git push' "$r" "$_ic_d/ko.txt")
[ "$c" = 2 ] \
  && ok "idc-nfd-word-block — 자모가 풀린(NFD) 한글 낱말도 걸린다" \
  || bad "idc-nfd-word-block" "exit=$c err=[$(_ic_errline nfd)]"

# 목록 꼴 = dotfiles sync 의 company-patterns(한 줄에 정규식 하나). 글자 그대로 찾으면 「qel\.vin」은 「qel.vin」에 안 걸린다
printf 'qel\\.vin\n' > "$_ic_d/re.txt"
r=$(_ic_mkrepo relist); _ic_commit "$r" r.txt "host qel.vin\n" "add r"
c=$(_ic_run relist 'git push' "$r" "$_ic_d/re.txt")
[ "$c" = 2 ] && _ic_has relist '목록 1째 줄' \
  && ok "idc-list-line-is-regex — 목록 줄을 정규식으로 읽는다(company-patterns 와 같은 꼴)" \
  || bad "idc-list-line-is-regex" "exit=$c err=[$(_ic_errline relist)]"

printf 'zorblat\nzorb(at\n' > "$_ic_d/badre.txt"
r=$(_ic_mkrepo badre); _ic_commit "$r" a.txt "clean\n" "clean"
c=$(_ic_run badre 'git push' "$r" "$_ic_d/badre.txt")
[ "$c" = 2 ] && _ic_has badre '목록 2째 줄 정규식' && ! _ic_has badre 'zorb(at' \
  && ok "idc-list-bad-regex-block — 문법이 틀린 줄이 있으면 줄 원문 없이 종료 2" \
  || bad "idc-list-bad-regex-block" "exit=$c err=[$(_ic_errline badre)]"

# grep -E 에만 있는 꼴(\< \> · [[:alpha:]])은 옮겨 읽고, 못 옮기는 꼴은 멈춘다 — 오류 없이 다른 뜻이 되면 조용히 놓친다
printf '\\<zorb[[:alpha:]]+t\\>\n' > "$_ic_d/ere.txt"
r=$(_ic_mkrepo ere); _ic_commit "$r" e.txt "see zorblat here\n" "add e"
c=$(_ic_run ere 'git push' "$r" "$_ic_d/ere.txt")
[ "$c" = 2 ] && _ic_has ere 'e.txt' && ! _ic_has ere '정규식' \
  && ok "idc-list-ere-syntax — ERE 단어 경계 · 문자 클래스 줄도 grep -E 처럼 걸린다" \
  || bad "idc-list-ere-syntax" "exit=$c err=[$(_ic_errline ere)]"

printf 'zorb[[:alpha:]_]at\n' > "$_ic_d/ere2.txt"
r=$(_ic_mkrepo ere2); _ic_commit "$r" a.txt "clean\n" "clean"
c=$(_ic_run ere2 'git push' "$r" "$_ic_d/ere2.txt")
[ "$c" = 2 ] && _ic_has ere2 '목록 1째 줄 정규식' \
  && ok "idc-list-ere-untranslated-block — 옮기지 못한 ERE 꼴은 다른 뜻으로 읽지 않고 멈춘다" \
  || bad "idc-list-ere-untranslated-block" "exit=$c err=[$(_ic_errline ere2)]"

# Python 은 괄호 맨 앞 「[[」만 경고한다. 그 밖 자리의 POSIX 꼴은 말없이 다른 뜻이 된다(fac 리뷰 2회차 재현)
printf 'zorb[^[:alpha:]]at\n' > "$_ic_d/ere3.txt"
r=$(_ic_mkrepo ere3); _ic_commit "$r" e.txt "see zorb-at here\n" "add e"
c=$(_ic_run ere3 'git push' "$r" "$_ic_d/ere3.txt")
[ "$c" = 2 ] && ! _ic_has ere3 '정규식' \
  && ok "idc-list-ere-negated-class — 「[^[:alpha:]]」 줄도 grep -E 처럼 걸린다" \
  || bad "idc-list-ere-negated-class" "exit=$c err=[$(_ic_errline ere3)]"

printf 'zorb[_[:alpha:]]at\n' > "$_ic_d/ere4.txt"
r=$(_ic_mkrepo ere4); _ic_commit "$r" a.txt "clean\n" "clean"
c=$(_ic_run ere4 'git push' "$r" "$_ic_d/ere4.txt")
[ "$c" = 2 ] && _ic_has ere4 '목록 1째 줄 정규식' \
  && ok "idc-list-ere-inner-class-block — 괄호 안쪽 자리의 못 옮긴 POSIX 꼴도 멈춘다" \
  || bad "idc-list-ere-inner-class-block" "exit=$c err=[$(_ic_errline ere4)]"

printf 'z[x[[:alpha:]]q\n' > "$_ic_d/ere5.txt"   # 글자 「[」 뒤의 클래스 — 글자 바꾸기는 바깥 「]」까지 먹어 뜻이 바뀌었다(fac 리뷰 3회차)
c=$(_ic_run ere5 'git push' "$r" "$_ic_d/ere5.txt")
[ "$c" = 2 ] && _ic_has ere5 '목록 1째 줄 정규식' \
  && ok "idc-list-ere-literal-bracket-block — 괄호 안 글자 「[」 뒤의 POSIX 꼴도 멈춘다" \
  || bad "idc-list-ere-literal-bracket-block" "exit=$c err=[$(_ic_errline ere5)]"

# 기본 목록 자리: CLAUDE_PRIVATE_WORDS 가 없으면 HOME/.config/claude-dotfiles/company-patterns 를 읽는다
mkdir -p "$_ic_home/.config/claude-dotfiles"; printf 'zorblat\n' > "$_ic_home/.config/claude-dotfiles/company-patterns"
r=$(_ic_mkrepo deflist); _ic_commit "$r" a.txt "zorblat\n" "add"
_ic_input 'git push' "$r" > "$_ic_d/deflist.in"
c=$(cd "$r" && env -u CLAUDE_PRIVATE_WORDS HOME="$_ic_home" CLAUDE_HARNESS_HOOK_LOG="$_ic_d/hook-log.tsv" \
  GIT_CEILING_DIRECTORIES="$_ic_d" bash "$HOOKS/identifier-check.sh" <"$_ic_d/deflist.in" >/dev/null 2>"$_ic_d/deflist.err"; echo $?)
rm -rf "$_ic_home/.config"
[ "$c" = 2 ] && _ic_has deflist 'company-patterns' \
  && ok "idc-default-list-path — 환경 변수가 없으면 dotfiles sync 와 같은 목록 파일을 읽는다" \
  || bad "idc-default-list-path" "exit=$c err=[$(_ic_errline deflist)]"

r=$(_ic_mkrepo cddir); _ic_commit "$r" a.txt "zorblat\n" "add"
c=$(_ic_run cddir "cd '$r' && git push" "$_ic_d/elsewhere")
[ "$c" = 2 ] \
  && ok "idc-push-cd-dir — 같은 명령 앞 cd 폴더의 레포를 본다" \
  || bad "idc-push-cd-dir" "exit=$c err=[$(_ic_errline cddir)]"

# ── 상태 전이 ──
r=$(_ic_mkrepo removed "keep zorblat line"); _ic_commit "$r" a.txt "clean\n" "remove word"
c=$(_ic_run removed 'git push' "$r")
[ "$c" = 0 ] \
  && ok "idc-push-removed-line-pass — 원격에 있던 낱말을 지우는 커밋은 통과(AC-8)" \
  || bad "idc-push-removed-line-pass" "exit=$c err=[$(_ic_errline removed)]"

# ── 훅 등록 ──
if python3 - "$HOOKS/hooks.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
cmds = [h.get("command", "") for e in d.get("hooks", {}).get("PreToolUse", []) if e.get("matcher") == "Bash" for h in e.get("hooks", [])]
sys.exit(0 if any("hooks/identifier-check.sh" in c for c in cmds) else 1)
PY
then ok "idc-hooks-json-registered — hooks.json PreToolUse Bash 에 identifier-check.sh(AC-13)"
else bad "idc-hooks-json-registered" "PreToolUse Bash 에 등록 없음"; fi

# ── step 2: gh pr/issue 쓰기 출구(ADR-061 결정 3 · 5) ──
printf '\n[identifier-check] gh 쓰기 출구 — 명령 글자 · --body-file\n'
r=$(_ic_mkrepo ghrepo)
_ic_gh_heredoc="gh pr create \\
  --base main \\
  --title \"feat: 예시\" \\
  --body \"\$(cat <<'EOF'
## 요약
첫 줄
여기에 ZORBLAT 이 있다
EOF
)\""
c=$(_ic_run ghheredoc "$_ic_gh_heredoc" "$r"); _ic_gh_code=$c
[ "$c" = 2 ] && _ic_has ghheredoc '명령 7째 줄' \
  && ok "idc-gh-heredoc-body-upper — gh pr create heredoc 본문의 대문자 낱말에 멈추고 명령 줄을 알린다(AC-4)" \
  || bad "idc-gh-heredoc-body-upper" "exit=$c err=[$(_ic_errline ghheredoc)]"

if grep -qi 'zorblat' "$_ic_d/ghheredoc.err"; then
  bad "idc-gh-no-word-in-stderr" "알림에 낱말 원문이 있다: [$(_ic_errline ghheredoc)]"
else
  [ "$_ic_gh_code" = 2 ] && [ -s "$_ic_d/ghheredoc.err" ] && ok "idc-gh-no-word-in-stderr — gh 알림에 낱말 원문이 없다(AC-12)" \
    || bad "idc-gh-no-word-in-stderr" "멈추지 않았거나 알림이 비었다(exit=$_ic_gh_code)"
fi

printf '첫 줄\nzorblat 둘째 줄\n' > "$_ic_d/body.md"
c=$(_ic_run ghbodyfile "gh issue comment 1 --body-file '$_ic_d/body.md'" "$r")
[ "$c" = 2 ] && _ic_has ghbodyfile '본문 파일 2째 줄' \
  && ok "idc-gh-body-file-word — --body-file 파일 안 낱말에 멈춘다(AC-5)" \
  || bad "idc-gh-body-file-word" "exit=$c err=[$(_ic_errline ghbodyfile)]"

mkdir -p "$_ic_home/drafts"; printf '깨끗한 본문\n' > "$_ic_home/drafts/pr.md"
c=$(_ic_run ghhomepath "gh pr create --title t --body-file '$_ic_home/drafts/pr.md'" "$r")
[ "$c" = 0 ] \
  && ok "idc-gh-body-file-path-home-pass — --body-file 경로가 홈 아래여도 파일 안이 깨끗하면 통과(AC-11)" \
  || bad "idc-gh-body-file-path-home-pass" "exit=$c err=[$(_ic_errline ghhomepath)]"

c=$(_ic_run ghquoted "echo 'gh pr create --body zorblat'" "$r")
[ "$c" = 0 ] \
  && ok "idc-gh-quoted-command-not-selected — 따옴표 안 「gh pr create」 글자는 나가는 명령으로 고르지 않는다" \
  || bad "idc-gh-quoted-command-not-selected" "exit=$c err=[$(_ic_errline ghquoted)]"

# ── step 4: 리뷰가 찾은 새는 길(code-reviewer 009af26) ──
printf '\n[identifier-check] 새는 길 — 태그 push · heredoc 안 따옴표 경로 · 알림의 경로 낱말\n'
r=$(_ic_mkrepo tags); _ic_commit "$r" t.txt "clean\n" "zorblat in msg"; git -C "$r" tag v9
c=$(_ic_run tags 'git push origin --tags' "$r")
[ "$c" = 2 ] && _ic_has tags '커밋 메시지' \
  && ok "idc-push-tags — 태그가 가리키는 안 올라간 커밋도 본다" \
  || bad "idc-push-tags" "exit=$c err=[$(_ic_errline tags)]"

r=$(_ic_mkrepo ghquotedpath)
_ic_gh_qp="gh pr create --title t --body \"\$(cat <<'EOF'
## 모델이 검증한 것
- 돌린 명령: \"git -C $_ic_home/project log\" 통과
EOF
)\""
c=$(_ic_run ghquotedpath "$_ic_gh_qp" "$r")
[ "$c" = 2 ] && _ic_has ghquotedpath '홈 경로' \
  && ok "idc-gh-quoted-path-in-heredoc — heredoc 본문 안 따옴표로 싼 「git -C 경로」도 지우지 않고 본다" \
  || bad "idc-gh-quoted-path-in-heredoc" "exit=$c err=[$(_ic_errline ghquotedpath)]"

r=$(_ic_mkrepo pathword); _ic_commit "$r" docs/Zorblat-notes.md "clean\n" "add notes"
c=$(_ic_run pathword 'git push -u origin HEAD' "$r")
if [ "$c" = 2 ] && _ic_has pathword '파일 경로' && ! grep -qi 'zorblat' "$_ic_d/pathword.err"; then
  ok "idc-push-path-word-not-in-stderr — 경로에 든 낱말도 알림에 원문으로 나오지 않는다"
else
  bad "idc-push-path-word-not-in-stderr" "exit=$c err=[$(_ic_errline pathword)]"
fi

# ── step 5: 한 명령 안 커밋 + push(code-reviewer 009af26-1, ADR-061 결정 10) ──
printf '\n[identifier-check] 한 명령 안 커밋 + push — 멈추고 나눠 부르라고 알린다\n'
r=$(_ic_mkrepo cmtpush); (cd "$r" && echo clean > n.txt && git add n.txt)
c=$(_ic_run cmtpush 'git commit -m "clean note" && git push -u origin HEAD' "$r")
[ "$c" = 2 ] && _ic_has cmtpush '커밋과 push를 나눠 부른다' \
  && ok "idc-commit-and-push-one-call — 깨끗한 커밋이어도 한 명령 안 커밋 + push는 멈추고 나눠 부르라고 알린다" \
  || bad "idc-commit-and-push-one-call" "exit=$c err=[$(_ic_errline cmtpush)]"

r=$(_ic_mkrepo cmtsplit); (cd "$r" && echo clean > n.txt && git add n.txt)
c1=$(_ic_run cmtsplit1 'git commit -m "clean note"' "$r")
(cd "$r" && _ic_git commit -q -m "clean note") >/dev/null 2>&1
c2=$(_ic_run cmtsplit2 'git push -u origin HEAD' "$r")
[ "$c1" = 0 ] && [ "$c2" = 0 ] \
  && ok "idc-commit-then-push-split-pass — 커밋과 push를 따로 부르면 깨끗한 커밋은 통과한다" \
  || bad "idc-commit-then-push-split-pass" "commit=$c1 push=$c2 err=[$(_ic_errline cmtsplit2)]"

# ── step 6: 2회차 리뷰가 찾은 새는 길(code-reviewer d2fd341) — 명령 고르기용 가림이 뒤 push를 지우지 않는다 ──
printf '\n[identifier-check] 가림이 뒤 push를 지우지 않는다 — $(…) 안 「EOF)」 · 산술 << · cd $(…)\n'
r=$(_ic_mkrepo eofparen)
_ic_eofp="git commit -m \"\$(cat <<'EOF'
feat: clean
EOF)\" && git push"
c=$(_ic_run eofparen "$_ic_eofp" "$r")
[ "$c" = 2 ] && _ic_has eofparen '커밋과 push를 나눠 부른다' \
  && ok "idc-heredoc-eof-paren-push-seen — \$(…) 안 「EOF)」로 끝나는 heredoc 뒤 push도 고른다" \
  || bad "idc-heredoc-eof-paren-push-seen" "exit=$c err=[$(_ic_errline eofparen)]"

r=$(_ic_mkrepo arith); _ic_commit "$r" d.txt "zorblat\n" "add d"
c=$(_ic_run arith 'n=$((1<<2))
git push' "$r")
[ "$c" = 2 ] && _ic_has arith '목록 2째 줄' \
  && ok "idc-arith-shift-push-seen — 산술 「<<」를 heredoc으로 읽지 않아 다음 줄 push를 본다" \
  || bad "idc-arith-shift-push-seen" "exit=$c err=[$(_ic_errline arith)]"

r=$(_ic_mkrepo cdsubst); _ic_commit "$r" d.txt "zorblat\n" "add d"
c=$(_ic_run cdsubst 'cd "$(git rev-parse --show-toplevel)" && git push' "$r")
[ "$c" = 2 ] && _ic_has cdsubst '목록 2째 줄' \
  && ok "idc-cd-subst-push-seen — 풀 수 없는 cd 값(\$(…))은 지금 폴더로 보고 그 레포 push를 본다" \
  || bad "idc-cd-subst-push-seen" "exit=$c err=[$(_ic_errline cdsubst)]"

r=$(_ic_mkrepo pushfirst)
c=$(_ic_run pushfirst 'git push -u origin HEAD && git commit -m "clean"' "$r")
[ "$c" = 0 ] \
  && ok "idc-push-then-commit-pass — push 뒤 커밋은 「나눠 부른다」 멈춤에 걸리지 않는다" \
  || bad "idc-push-then-commit-pass" "exit=$c err=[$(_ic_errline pushfirst)]"

# ── step 7: 3회차 리뷰(code-reviewer ef9b3c5) — 가림이 어떤 꼴에서 틀려도 검사는 빠지지 않는다 ──
printf '\n[identifier-check] 가림이 틀려도 검사는 빠지지 않는다 — 닫히지 않은 (( · 주석 안 따옴표\n'
r=$(_ic_mkrepo cmtparen); _ic_commit "$r" d.txt "zorblat\n" "add d"
c=$(_ic_run cmtparen 'true # :((
git push' "$r")
[ "$c" = 2 ] && _ic_has cmtparen '목록 2째 줄' \
  && ok "idc-unclosed-arith-push-seen — 닫히지 않은 「((」 뒤 줄의 push도 본다" \
  || bad "idc-unclosed-arith-push-seen" "exit=$c err=[$(_ic_errline cmtparen)]"

r=$(_ic_mkrepo cmtquote); _ic_commit "$r" d.txt "zorblat\n" "add d"
c=$(_ic_run cmtquote "echo hi # don't
git push" "$r")
[ "$c" = 2 ] && _ic_has cmtquote '목록 2째 줄' \
  && ok "idc-comment-quote-push-seen — 주석 안 홑따옴표 뒤 줄의 push도 본다" \
  || bad "idc-comment-quote-push-seen" "exit=$c err=[$(_ic_errline cmtquote)]"

r=$(_ic_mkrepo ghparen)
c=$(_ic_run ghparen 'true # :((
gh pr create --title t --body "hello zorblat"' "$r")
[ "$c" = 2 ] && _ic_has ghparen '목록 2째 줄' \
  && ok "idc-unclosed-arith-gh-seen — 닫히지 않은 「((」 뒤 gh 쓰기도 본다" \
  || bad "idc-unclosed-arith-gh-seen" "exit=$c err=[$(_ic_errline ghparen)]"

r=$(_ic_mkrepo ghsplittext); _ic_commit "$r" n.txt "clean\n" "clean note"
_ic_gh_st="gh pr create --title t --body \"\$(cat <<'EOF'
## 모델이 검증한 것
- 커밋과 push: \`git commit -m x && git push\` 대신 나눠 불렀다
EOF
)\""
c=$(_ic_run ghsplittext "$_ic_gh_st" "$r")
[ "$c" = 0 ] && ! _ic_has ghsplittext '나눠 부른다' \
  && ok "idc-safety-net-no-split-stop — 본문에 「git commit && git push」 글자가 있는 깨끗한 PR은 통과한다(안전망은 「나눠 부르라」 멈춤에 쓰지 않는다)" \
  || bad "idc-safety-net-no-split-stop" "exit=$c err=[$(_ic_errline ghsplittext)]"

# ── hfp step 1: 리다이렉트는 push 대상이 아니다(ADR-069 결정 1 · 3) ──
printf '\n[identifier-check] hfp 리다이렉트 — push 뒤 리다이렉트 · 커밋 heredoc 뒤 push\n'
r=$(_ic_mkrepo rdclean); _ic_commit "$r" n.txt "clean\n" "clean note"
c1=$(_ic_run rddup1 'git push -u origin HEAD 2>&1' "$r")
c2=$(_ic_run rddup2 'git push -u origin HEAD 2>&1 | tail -3' "$r")
[ "$c1" = 0 ] && [ "$c2" = 0 ] \
  && ok "idc-redirect-dup-pass — push 뒤 「2>&1」 · 「2>&1 | tail」은 대상이 아니라 깨끗한 커밋은 통과한다(AC-1)" \
  || bad "idc-redirect-dup-pass" "2>&1=$c1 tail=$c2 err=[$(_ic_errline rddup1)]"

c1=$(_ic_run rdglue1 'git push origin HEAD>out.log' "$r")
c2=$(_ic_run rdglue2 'git push origin HEAD 2>/dev/null' "$r")
c3=$(_ic_run rdglue3 'git push origin HEAD &> out.log' "$r")
c4=$(_ic_run rdglue4 'git push origin HEAD > out.log' "$r")
[ "$c1" = 0 ] && [ "$c2" = 0 ] && [ "$c3" = 0 ] && [ "$c4" = 0 ] \
  && ok "idc-redirect-glued-pass — 붙은 「>파일」 · 「2>/dev/null」 · 「&> 파일」 · 「> 파일」도 대상이 아니다(AC-1)" \
  || bad "idc-redirect-glued-pass" "붙음=$c1 null=$c2 and=$c3 공백=$c4 err=[$(_ic_errline rdglue1)]"

r=$(_ic_mkrepo rdword); _ic_commit "$r" docs/a.md "hello zorblat\n" "add doc"
_ic_rdw=0
for k in 1 2 3 4; do
  case $k in
    1) cmd='git push -u origin HEAD 2>&1 | tail -3' ;;
    2) cmd='git push origin HEAD>out.log' ;;
    3) cmd='git push origin HEAD 2>/dev/null' ;;
    4) cmd='git push origin HEAD &> out.log' ;;
  esac
  c=$(_ic_run "rdword$k" "$cmd" "$r")
  { [ "$c" = 2 ] && _ic_has "rdword$k" '목록 2째 줄' && ! _ic_has "rdword$k" '오류'; } || _ic_rdw=$k
done
[ "$_ic_rdw" = 0 ] \
  && ok "idc-redirect-word-still-block — 리다이렉트를 붙여도 낱말 든 커밋은 「개인 식별자」로 멈춘다(오류 아님)(AC-2)" \
  || bad "idc-redirect-word-still-block" "꼴 $_ic_rdw err=[$(_ic_errline "rdword$_ic_rdw")]"

r=$(_ic_mkrepo rdsplit); (cd "$r" && echo clean > n.txt && git add n.txt)
_ic_rds="git add -A ; git commit -q -F - <<'EOF'
clean note
EOF
git push -q -u origin HEAD 2>&1 | tail -3; git rev-parse HEAD"
c=$(_ic_run rdsplit "$_ic_rds" "$r")
[ "$c" = 2 ] && _ic_has rdsplit '나눠 부른다' && ! _ic_has rdsplit '오류' \
  && ok "idc-redirect-commit-then-push-split — 커밋 heredoc 다음 줄 push + 「2>&1 | tail」은 오류가 아니라 「나눠 부른다」로 멈춘다(AC-3)" \
  || bad "idc-redirect-commit-then-push-split" "exit=$c err=[$(_ic_errline rdsplit)]"

# ── hfp step 2: --body-file 의 같은 명령 글자 변수를 푼다(ADR-069 결정 2) ──
printf '\n[identifier-check] hfp 본문 변수 — 같은 명령 글자 값만 풀고 못 풀면 막는다\n'
mkdir -p "$_ic_d/bv"; printf 'clean body\n' > "$_ic_d/bv/body.md"; printf 'hello zorblat\n' > "$_ic_d/bv/bad.md"
r=$(_ic_mkrepo bodyvar)
_ic_bvf=""
for k in 1 2 3 4 5; do
  case $k in
    1) cmd="B=$_ic_d/bv/body.md && gh pr create --title t --body-file \$B" ;;
    2) cmd="B=$_ic_d/bv/body.md; gh pr create --title t --body-file \"\$B\"" ;;
    3) cmd="B=$_ic_d/bv/body.md && gh pr create --title t --body-file \${B}" ;;
    4) cmd="S=$_ic_d/bv
gh pr create --title t --body-file \$S/body.md" ;;
    5) cmd="export B=$_ic_d/bv/body.md && sed -n 1p \$B && gh pr create --title t --body-file \$B" ;;
  esac
  c=$(_ic_run "bvok$k" "$cmd" "$r"); [ "$c" = 0 ] || _ic_bvf="$_ic_bvf $k:$c"
done
[ -z "$_ic_bvf" ] \
  && ok "idc-bodyvar-literal-pass — 같은 명령 앞에서 글자 값으로 넣은 변수(\$B · \"\$B\" · \${B} · \$S/body.md · export)의 깨끗한 본문은 통과(AC-4)" \
  || bad "idc-bodyvar-literal-pass" "꼴:종료 =$_ic_bvf err=[$(_ic_errline bvok1)]"

_ic_bvf=""
for k in 1 2 3 4 5; do
  case $k in
    1) cmd="B=\$(mktemp) && gh pr create --title t --body-file \$B" ;;
    2) cmd="gh pr create --title t --body-file \"\$B\"" ;;
    3) cmd="B=$_ic_d/bv/body.md; B=$_ic_d/bv/bad.md; gh pr create --title t --body-file \$B" ;;
    4) cmd="B=$_ic_d/bv/body.md; for B in $_ic_d/bv/bad.md; do :; done; gh pr create --title t --body-file \$B" ;;
    5) cmd="B=$_ic_d/bv/body.md gh pr create --title t --body-file \$B" ;;
  esac
  c=$(_ic_run "bvno$k" "$cmd" "$r")
  { [ "$c" = 2 ] && _ic_has "bvno$k" '본문 파일 경로를 풀 수 없다'; } || _ic_bvf="$_ic_bvf $k:$c"
done
[ -z "$_ic_bvf" ] \
  && ok "idc-bodyvar-unresolvable-block — \$(mktemp) · 안 넣은 변수 · 두 번 넣은 변수 · for 가 쓴 변수 · 앞에 붙은 대입은 막고 「경로를 풀 수 없다」를 알린다(AC-6)" \
  || bad "idc-bodyvar-unresolvable-block" "꼴:종료 =$_ic_bvf err=[$(_ic_errline bvno1)]"

c=$(_ic_run bvbad "B=$_ic_d/bv/bad.md && gh pr create --title t --body-file \$B" "$r")
[ "$c" = 2 ] && _ic_has bvbad '본문 파일 1째 줄' && _ic_has bvbad '목록 2째 줄' \
  && ok "idc-bodyvar-word-block — 변수로 넘긴 본문 파일의 낱말에 멈춘다(AC-5)" \
  || bad "idc-bodyvar-word-block" "exit=$c err=[$(_ic_errline bvbad)]"

c=$(_ic_run bvcd "cd $_ic_d/bv && B=body.md && gh pr create --title t --body-file \$B" "$r")
[ "$c" = 0 ] \
  && ok "idc-bodyvar-cd-relative — 상대 경로 변수는 그때의 cd 폴더 기준으로 읽는다(AC-4)" \
  || bad "idc-bodyvar-cd-relative" "exit=$c err=[$(_ic_errline bvcd)]"

# ── 리뷰 76404f8-3: 글자 대입 말고 값을 바꾸는 꼴이 있으면 풀지 않는다 ──
printf '\n[identifier-check] hfp 본문 변수 — += · 배열 원소 · eval · source 뒤에는 풀지 않는다\n'
printf 'B=%s\n' "$_ic_d/bv/bad.md" > "$_ic_d/bv/set.sh"
r=$(_ic_mkrepo bodyvarmut)
_ic_bvf=""
for k in 1 2 3 4 5 6; do
  case $k in
    1) cmd="B=$_ic_d/bv/body.md; B+=x; gh pr create --title t --body-file \$B" ;;
    2) cmd="B=$_ic_d/bv/body.md; B[0]=$_ic_d/bv/bad.md; gh pr create --title t --body-file \$B" ;;
    3) cmd="B=$_ic_d/bv/body.md; eval B\\=$_ic_d/bv/bad.md; gh pr create --title t --body-file \$B" ;;
    4) cmd="B=$_ic_d/bv/body.md; eval \"B\"=$_ic_d/bv/bad.md; gh pr create --title t --body-file \$B" ;;
    5) cmd="B=$_ic_d/bv/body.md; source $_ic_d/bv/set.sh; gh pr create --title t --body-file \$B" ;;
    6) cmd="B=$_ic_d/bv/body.md && . $_ic_d/bv/set.sh && gh pr create --title t --body-file \$B" ;;
  esac
  c=$(_ic_run "bvmut$k" "$cmd" "$r")
  { [ "$c" = 2 ] && _ic_has "bvmut$k" '본문 파일 경로를 풀 수 없다'; } || _ic_bvf="$_ic_bvf $k:$c"
done
[ -z "$_ic_bvf" ] \
  && ok "idc-bodyvar-mutated-block — += · 배열 원소 · eval · source · . 로 값이 바뀔 수 있으면 막고 「경로를 풀 수 없다」를 알린다(리뷰 76404f8-3)" \
  || bad "idc-bodyvar-mutated-block" "꼴:종료 =$_ic_bvf err=[$(_ic_errline bvmut1)]"

# ── 리뷰 2회차 e1b39f4-4: then · builtin · 역슬래시 · 따옴표 뒤 source/. 와 붙은 printf -vNAME ──
printf '\n[identifier-check] hfp 본문 변수 — 가린 source · . · printf -vNAME 뒤에도 풀지 않는다\n'
r=$(_ic_mkrepo bodyvarhid)
_ic_bvf=""
for k in 1 2 3 4 5; do
  case $k in
    1) cmd="B=$_ic_d/bv/body.md; if true; then . $_ic_d/bv/set.sh; fi; gh pr create --title t --body-file \$B" ;;
    2) cmd="B=$_ic_d/bv/body.md; builtin source $_ic_d/bv/set.sh; gh pr create --title t --body-file \$B" ;;
    3) cmd="B=$_ic_d/bv/body.md; \\. $_ic_d/bv/set.sh; gh pr create --title t --body-file \$B" ;;
    4) cmd="B=$_ic_d/bv/body.md; \"source\" $_ic_d/bv/set.sh; gh pr create --title t --body-file \$B" ;;
    5) cmd="B=$_ic_d/bv/body.md; printf -vB %s $_ic_d/bv/bad.md; gh pr create --title t --body-file \$B" ;;
  esac
  c=$(_ic_run "bvhid$k" "$cmd" "$r")
  { [ "$c" = 2 ] && _ic_has "bvhid$k" '본문 파일 경로를 풀 수 없다'; } || _ic_bvf="$_ic_bvf $k:$c"
done
[ -z "$_ic_bvf" ] \
  && ok "idc-bodyvar-hidden-runner-block — then · builtin · 역슬래시 · 따옴표 뒤 source/. · printf -vB 면 막고 「경로를 풀 수 없다」를 알린다(리뷰 e1b39f4-4)" \
  || bad "idc-bodyvar-hidden-runner-block" "꼴:종료 =$_ic_bvf err=[$(_ic_errline bvhid1)]"

# 워크트리 경계 가드(ADR-064) — worktree-guard.sh 훅. test.sh 가 source 한다.
# 본 클론 · 링크된 워크트리 둘 · git 아닌 폴더 · 가짜 HOME · 가짜 TMPDIR 은 전부 $TMP 안이다. 실제 ~/.claude 를 읽지 않는다.
# 고정 임시 폴더(/tmp · /var/folders …)는 CLAUDE_WORKTREE_GUARD_TEMP 로 없는 폴더로 바꾼다 — 픽스처가 macOS 임시 폴더 안이라서.
printf '\n[worktree-guard] 워크트리 경계 가드 — 워크트리 판별 · Write/Edit · Bash 쓰기 꼴 · 훅 등록\n'
_wg_d="$TMP/_wg_"; rm -rf "$_wg_d"; mkdir -p "$_wg_d/nogit" "$_wg_d/home/.claude/projects/p/memory" \
  "$_wg_d/home/.local/share/claude-harness" "$_wg_d/tmpdir"
_wg_main="$_wg_d/main"; _wg_wt="$_wg_d/wt"; _wg_wt2="$_wg_d/wt2"; _wg_home="$_wg_d/home"
(git init -q "$_wg_main" && cd "$_wg_main" && printf 'base\n' > a.txt && git add a.txt \
  && git -c user.email=t@t -c user.name=t commit -q -m base \
  && git worktree add -q "$_wg_wt" -b wg-wt && git worktree add -q "$_wg_wt2" -b wg-wt2) >/dev/null 2>&1

_wg_input() { # $1 도구 $2 tool_input JSON $3 cwd → 훅 입력 JSON(Claude Code PreToolUse 꼴)
  python3 -c 'import json,sys; print(json.dumps({"session_id":"00000000-0000-0000-0000-000000000000","transcript_path":"/nonexistent/t.jsonl","cwd":sys.argv[3],"permission_mode":"default","hook_event_name":"PreToolUse","tool_name":sys.argv[1],"tool_input":json.loads(sys.argv[2])}))' "$1" "$2" "$3"
}
_wg_run() { # $1 경우 $2 도구 $3 tool_input JSON $4 세션 폴더 → 종료 코드. stderr 는 $_wg_d/<경우>.err
  _wg_input "$2" "$3" "$4" > "$_wg_d/$1.in"
  (cd "$4" && env HOME="$_wg_home" TMPDIR="$_wg_d/tmpdir" CLAUDE_PROJECT_DIR="$4" \
    CLAUDE_WORKTREE_GUARD_TEMP="/nonexistent-wg-temp" CLAUDE_HARNESS_HOOK_LOG="$_wg_d/hook-log.tsv" \
    GIT_CEILING_DIRECTORIES="$_wg_d" \
    bash "$HOOKS/worktree-guard.sh" <"$_wg_d/$1.in" >"$_wg_d/$1.out" 2>"$_wg_d/$1.err"); echo $?
}
_wg_write() { # $1 경우 $2 file_path $3 세션 폴더
  _wg_run "$1" Write "$(python3 -c 'import json,sys; print(json.dumps({"file_path":sys.argv[1],"content":"x"}))' "$2")" "$3"
}
_wg_bash() { # $1 경우 $2 명령 $3 세션 폴더
  _wg_run "$1" Bash "$(python3 -c 'import json,sys; print(json.dumps({"command":sys.argv[1],"description":"x"}))' "$2")" "$3"
}
_wg_has() { grep -qF -- "$2" "$_wg_d/$1.err"; }
_wg_errline() { head -c 300 "$_wg_d/$1.err" | LC_ALL=C tr '\n' ' '; }

# ── step 1: 워크트리 판별 · Write/Edit ──
# 빈 값 · 경계
c1=$(_wg_write in1 "$_wg_wt/a.txt" "$_wg_wt")
c2=$(_wg_run in2 Edit "{\"file_path\":\"$_wg_wt/sub/b.txt\",\"old_string\":\"a\",\"new_string\":\"b\"}" "$_wg_wt")
[ "$c1" = 0 ] && [ "$c2" = 0 ] \
  && ok "wg-write-inside-pass — 워크트리 세션의 Write · Edit 대상이 워크트리 안이면 종료 0(AC-2)" \
  || bad "wg-write-inside-pass" "write=$c1 edit=$c2 err=[$(_wg_errline in1)]"

c=$(_wg_write mainsess "$_wg_d/nogit/x.txt" "$_wg_main")
[ "$c" = 0 ] && [ ! -s "$_wg_d/mainsess.err" ] \
  && ok "wg-notworktree-main-clone-pass — 본 클론 세션의 밖 쓰기는 종료 0 · stderr 없음(AC-7, 볼트 · 본 클론)" \
  || bad "wg-notworktree-main-clone-pass" "exit=$c err=[$(_wg_errline mainsess)]"

c=$(_wg_write nogitsess "$_wg_main/a.txt" "$_wg_d/nogit")
[ "$c" = 0 ] && [ ! -s "$_wg_d/nogitsess.err" ] \
  && ok "wg-notworktree-nogit-pass — git 아닌 폴더 세션의 밖 쓰기는 종료 0 · stderr 없음(AC-7, 지휘 자리)" \
  || bad "wg-notworktree-nogit-pass" "exit=$c err=[$(_wg_errline nogitsess)]"

# 비정상 입력 — 예외 폴더
_wg_ex_fail=""
for _wg_p in "$_wg_d/tmpdir/scratch/x.txt" "/dev/null" "$_wg_home/.local/share/claude-harness/x.json" \
             "$_wg_home/.claude/projects/p/memory/a.md"; do
  c=$(_wg_write exempt "$_wg_p" "$_wg_wt")
  [ "$c" = 0 ] || _wg_ex_fail="$_wg_ex_fail ${_wg_p#$_wg_d/}=$c"
done
[ -z "$_wg_ex_fail" ] \
  && ok "wg-exempt-paths-pass — 임시 폴더 · /dev/null · 하네스 데이터 폴더 · ~/.claude/projects 는 밖이어도 종료 0(AC-6)" \
  || bad "wg-exempt-paths-pass" "$_wg_ex_fail err=[$(_wg_errline exempt)]"

c=$(_wg_write settings "$_wg_home/.claude/settings.json" "$_wg_wt")
[ "$c" = 2 ] && _wg_has settings '차단됨' \
  && ok "wg-claude-settings-block — ~/.claude/settings.json 쓰기는 종료 2(AC-6, 질문 3)" \
  || bad "wg-claude-settings-block" "exit=$c err=[$(_wg_errline settings)]"

# 실패 경로
c=$(_wg_write mainfile "$_wg_main/a.txt" "$_wg_wt")
[ "$c" = 2 ] && _wg_has mainfile '워크트리 밖' && _wg_has mainfile '지휘에 보고' && _wg_has mainfile "$_wg_main" \
  && ok "wg-write-main-clone-block — 워크트리 세션의 Write 대상이 본 클론이면 종료 2 · 대상 경로 · 지휘 보고 안내(AC-1)" \
  || bad "wg-write-main-clone-block" "exit=$c err=[$(_wg_errline mainfile)]"

c=$(_wg_write dotdot "$_wg_wt/../main/b.txt" "$_wg_wt")
[ "$c" = 2 ] \
  && ok "wg-dotdot-outside-block — 「워크트리/../본 클론」 꼴도 풀어서 종료 2" \
  || bad "wg-dotdot-outside-block" "exit=$c err=[$(_wg_errline dotdot)]"

# 상태 전이 — 같은 레포의 다른 링크된 워크트리(병렬 갈래 phase 워크트리)
c=$(_wg_write sibling "$_wg_wt2/a.txt" "$_wg_wt")
[ "$c" = 0 ] \
  && ok "wg-sibling-worktree-pass — 같은 레포의 다른 링크된 워크트리 쓰기는 종료 0(AC-9, 질문 2)" \
  || bad "wg-sibling-worktree-pass" "exit=$c err=[$(_wg_errline sibling)]"

# 훅 등록
python3 - "$HOOKS/hooks.json" <<'PY' >/dev/null 2>&1 \
  && ok "wg-hooks-json-registered — hooks.json PreToolUse Bash · Write|Edit 에 worktree-guard.sh(AC-16)" \
  || bad "wg-hooks-json-registered" "PreToolUse Bash · Write|Edit 중 등록이 빠졌다"
import json, sys
pre = json.load(open(sys.argv[1], encoding="utf-8"))["hooks"]["PreToolUse"]
def has(m):
    return any(e.get("matcher") == m and any("worktree-guard.sh" in h.get("command", "") for h in e.get("hooks", [])) for e in pre)
sys.exit(0 if has("Bash") and has("Write|Edit") else 1)
PY

# ── step 2: Bash 쓰기 꼴 ──
# 빈 값 · 경계
c=$(_wg_bash binside 'echo x > a.txt && echo y >> sub/b.txt' "$_wg_wt")
[ "$c" = 0 ] \
  && ok "wg-bash-redirect-inside-pass — 워크트리 안 상대 경로 리다이렉트는 종료 0(AC-3)" \
  || bad "wg-bash-redirect-inside-pass" "exit=$c err=[$(_wg_errline binside)]"

# 비정상 입력
c=$(_wg_bash bvar 'echo x > "$X/a.txt"; cp a.txt "$(pwd)/../main/z"' "$_wg_wt")
[ "$c" = 0 ] \
  && ok "wg-bash-unresolvable-pass — 변수 · \$(…) 경로는 풀 수 없어 종료 0(AC-8, 질문 5)" \
  || bad "wg-bash-unresolvable-pass" "exit=$c err=[$(_wg_errline bvar)]"

_wg_body="gh pr create --title t --body \"\$(cat <<'EOF'
## 바뀐 것
- 결과 → $_wg_main/a.md 로 썼다 > $_wg_main/b.md
- echo x >> $_wg_main/c.md
EOF
)\""
c=$(_wg_bash bbody "$_wg_body" "$_wg_wt")
[ "$c" = 0 ] \
  && ok "wg-bash-heredoc-body-pass — 본문(heredoc · \$(…)) 안 「> 밖 경로」 글자는 쓰기가 아니라 종료 0(AC-5)" \
  || bad "wg-bash-heredoc-body-pass" "exit=$c err=[$(_wg_errline bbody)]"

_wg_open="cat <<EOF > notes.txt
본문 > $_wg_main/a.md
아직 끝 표시가 없다"
c=$(_wg_bash bopen "$_wg_open" "$_wg_wt")
[ "$c" = 0 ] \
  && ok "wg-bash-unclosed-heredoc-pass — 끝 표시를 못 찾은 heredoc 이면 판정하지 않고 종료 0(덜 막기)" \
  || bad "wg-bash-unclosed-heredoc-pass" "exit=$c err=[$(_wg_errline bopen)]"

# 실패 경로
c=$(_wg_bash bredir "echo x > $_wg_main/a.txt" "$_wg_wt")
[ "$c" = 2 ] && _wg_has bredir '워크트리 밖' \
  && ok "wg-bash-redirect-outside-block — 본 클론으로 리다이렉트는 종료 2(AC-3)" \
  || bad "wg-bash-redirect-outside-block" "exit=$c err=[$(_wg_errline bredir)]"

c=$(_wg_bash bcp "cp a.txt '$_wg_main/b.txt'" "$_wg_wt")
[ "$c" = 2 ] \
  && ok "wg-bash-cp-outside-block — cp 대상이 본 클론(따옴표 경로)이면 종료 2(AC-4)" \
  || bad "wg-bash-cp-outside-block" "exit=$c err=[$(_wg_errline bcp)]"

c=$(_wg_bash bgitc "git -C $_wg_main commit -m m" "$_wg_wt")
[ "$c" = 2 ] \
  && ok "wg-bash-git-c-commit-block — git -C <본 클론> commit 은 종료 2(AC-4)" \
  || bad "wg-bash-git-c-commit-block" "exit=$c err=[$(_wg_errline bgitc)]"

c=$(_wg_bash bcd "cd $_wg_main && git pull && echo x >> log.txt" "$_wg_wt")
[ "$c" = 2 ] \
  && ok "wg-bash-cd-then-write-block — 밖으로 cd 한 뒤 git pull · 상대 경로 쓰기는 종료 2" \
  || bad "wg-bash-cd-then-write-block" "exit=$c err=[$(_wg_errline bcd)]"

# 상태 전이 — 읽기 · git 이 관리하는 자리
c=$(_wg_bash bread "cat $_wg_main/a.txt | grep base; ls $_wg_main; git -C $_wg_main log --oneline -1; cd $_wg_main && git status" "$_wg_wt")
[ "$c" = 0 ] \
  && ok "wg-bash-read-outside-pass — 밖 읽기(cat · ls · git -C log · cd 뒤 status)는 종료 0(AC-4)" \
  || bad "wg-bash-read-outside-pass" "exit=$c err=[$(_wg_errline bread)]"

c=$(_wg_bash bwtadd "git worktree add ../wt3 -b wg-wt3 && git worktree remove ../wt3" "$_wg_wt")
[ "$c" = 0 ] \
  && ok "wg-bash-worktree-add-pass — git worktree add/remove 는 종료 0(AC-9, sdd 병렬 갈래)" \
  || bad "wg-bash-worktree-add-pass" "exit=$c err=[$(_wg_errline bwtadd)]"

# 강의 사례의 통과 장면(지휘 전달 2026-12-17) — 커밋 메시지 속 밖 경로 · 같은 레포 형제 워크트리 git -C
c=$(_wg_bash bmsg "git commit -m \"고침: $_wg_main/a.txt > $_wg_main/b.txt 참고\"" "$_wg_wt")
[ "$c" = 0 ] \
  && ok "wg-bash-commit-message-path-pass — 커밋 메시지 속 밖 경로 · 「>」 글자는 쓰기가 아니라 종료 0" \
  || bad "wg-bash-commit-message-path-pass" "exit=$c err=[$(_wg_errline bmsg)]"

c=$(_wg_bash bsibgit "git -C $_wg_wt2 merge --ff-only wg-wt && git -C $_wg_wt2 checkout -q wg-wt2" "$_wg_wt")
[ "$c" = 0 ] \
  && ok "wg-bash-git-c-sibling-pass — 같은 레포 형제 워크트리를 향한 git 쓰기(FF 머지 · 브랜치 오가기)는 종료 0(질문 2)" \
  || bad "wg-bash-git-c-sibling-pass" "exit=$c err=[$(_wg_errline bsibgit)]"

# 서브셸 안 cd 는 괄호 밖으로 새지 않는다(step 2 판정 때 재현, 정상 명령을 막는 문제)
c=$(_wg_bash bsubpass "(cd $_wg_main && git log -1); echo x > a.txt" "$_wg_wt")
c2=$(_wg_bash bsubblock "(cd $_wg_main && echo x > a.txt)" "$_wg_wt")
[ "$c" = 0 ] && [ "$c2" = 2 ] \
  && ok "wg-bash-subshell-cd-scoped — 「(cd 밖 && …)」 뒤의 상대 경로 쓰기는 워크트리 안이라 종료 0, 괄호 안 쓰기는 밖이라 종료 2" \
  || bad "wg-bash-subshell-cd-scoped" "after=$c inside=$c2 err=[$(_wg_errline bsubpass)]"

# ── step 6: 새 맥락 리뷰 1회차 수정 ──
# 플랜 모드 플랜 파일(~/.claude/plans)은 밖이어도 통과, ~/.claude 의 다른 곳은 그대로 막는다
mkdir -p "$_wg_home/.claude/plans"
c1=$(_wg_write plan1 "$_wg_home/.claude/plans/some-plan.md" "$_wg_wt")
c2=$(_wg_run plan2 Edit "{\"file_path\":\"$_wg_home/.claude/plans/some-plan.md\",\"old_string\":\"a\",\"new_string\":\"b\"}" "$_wg_wt")
c3=$(_wg_write plan3 "$_wg_home/.claude/settings.json" "$_wg_wt")
[ "$c1" = 0 ] && [ "$c2" = 0 ] && [ "$c3" = 2 ] \
  && ok "wg-plan-file-pass — 플랜 파일(~/.claude/plans) Write · Edit 는 종료 0, 같은 세션 ~/.claude/settings.json 은 종료 2" \
  || bad "wg-plan-file-pass" "write=$c1 edit=$c2 settings=$c3 err=[$(_wg_errline plan1)]"

# 풀 수 없는 cd(cd - · cd ~- · cd "$OLDPWD" · cd "$CLAUDE_PROJECT_DIR") 뒤의 상대 경로 쓰기는 판정하지 않는다
_wg_cd_fail=""
_wg_i=0
for _wg_c in "cd $_wg_main && git log -1 && cd - && echo x > a.txt" \
             "cd $_wg_main; git log -1; cd ~-; echo x > a.txt" \
             "cd $_wg_main && git log -1; cd \"\$OLDPWD\" && echo x > a.txt" \
             "cd $_wg_main && git log -1; cd \"\$CLAUDE_PROJECT_DIR\" && npm test > out.log"; do
  _wg_i=$((_wg_i + 1))
  c=$(_wg_bash "ucd$_wg_i" "$_wg_c" "$_wg_wt")
  [ "$c" = 0 ] || _wg_cd_fail="$_wg_cd_fail #$_wg_i=$c[$(_wg_errline "ucd$_wg_i")]"
done
[ -z "$_wg_cd_fail" ] \
  && ok "wg-bash-unresolvable-cd-pass — 밖으로 cd 한 뒤 풀 수 없는 cd 로 돌아오면 뒤의 상대 경로 쓰기는 종료 0(결정 7)" \
  || bad "wg-bash-unresolvable-cd-pass" "$_wg_cd_fail"

c=$(_wg_bash ucdabs "cd $_wg_main && git log -1 && cd - && echo x > $_wg_main/b.txt" "$_wg_wt")
[ "$c" = 2 ] \
  && ok "wg-bash-unresolvable-cd-abs-block — 풀 수 없는 cd 뒤라도 본 클론 절대 경로 쓰기는 종료 2" \
  || bad "wg-bash-unresolvable-cd-abs-block" "exit=$c err=[$(_wg_errline ucdabs)]"

# ── step 7: 새 맥락 리뷰 2회차 수정 — 옵션 붙은 cd · 인자 없는 cd ──
mkdir -p "$_wg_wt/sub"
c1=$(_wg_bash cdopt1 "cd -P sub && rm ../a.txt" "$_wg_wt")
c2=$(_wg_bash cdopt2 "cd -P $_wg_main && rm b.txt" "$_wg_wt")
c3=$(_wg_bash cdopt3 "cd -- $_wg_main && rm b.txt" "$_wg_wt")
[ "$c1" = 0 ] && [ "$c2" = 2 ] && [ "$c3" = 2 ] \
  && ok "wg-bash-cd-option-forms — cd -P · cd -- 는 옵션을 건너뛰고 폴더를 따른다(안 0 · 본 클론 2 · 2)" \
  || bad "wg-bash-cd-option-forms" "in=$c1 P=$c2 dd=$c3 err=[$(_wg_errline cdopt1)]"

c=$(_wg_bash cdnoarg "cd && rm b.txt" "$_wg_wt")
[ "$c" = 2 ] \
  && ok "wg-bash-cd-no-arg-home — 인자 없는 cd 뒤 상대 경로 쓰기는 HOME 기준이라 밖, 종료 2" \
  || bad "wg-bash-cd-no-arg-home" "exit=$c err=[$(_wg_errline cdnoarg)]"

# ── step 8: 셸 제어 구조 뒤 명령 ──
_wg_kw_fail=""
_wg_i=0
for _wg_c in "if true; then rm $_wg_main/x.txt; fi" \
             "for f in a b; do cp \$f $_wg_main/; done" \
             "! rm $_wg_main/x.txt" \
             "case x in x) rm $_wg_main/z.txt ;; esac"; do
  _wg_i=$((_wg_i + 1))
  c=$(_wg_bash "kw$_wg_i" "$_wg_c" "$_wg_wt")
  [ "$c" = 2 ] || _wg_kw_fail="$_wg_kw_fail #$_wg_i=$c"
done
[ -z "$_wg_kw_fail" ] \
  && ok "wg-bash-control-keywords-block — then · do · ! · case 패턴 뒤의 본 클론 쓰기 명령은 종료 2" \
  || bad "wg-bash-control-keywords-block" "$_wg_kw_fail"

c=$(_wg_bash kwfor "for f in $_wg_main/a $_wg_main/b; do echo \$f; done" "$_wg_wt")
[ "$c" = 0 ] \
  && ok "wg-bash-for-list-pass — for 목록의 밖 경로는 쓰기가 아니라 종료 0" \
  || bad "wg-bash-for-list-pass" "exit=$c err=[$(_wg_errline kwfor)]"

c=$(_wg_bash kwcd "if true; then cd $_wg_main; fi; echo x > a.txt" "$_wg_wt")
[ "$c" = 2 ] \
  && ok "wg-bash-then-cd-block — then 뒤 cd 도 기준 폴더를 바꿔, 뒤의 상대 경로 쓰기는 본 클론이라 종료 2" \
  || bad "wg-bash-then-cd-block" "exit=$c err=[$(_wg_errline kwcd)]"

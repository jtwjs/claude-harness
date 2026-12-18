# 학습 카드 검사(ADR-066) — plugins/claude-harness/scripts/catalog_card.py 의 check · to. test.sh 가 source 한다.
# 카드 파일 · 가짜 지휘 설정은 전부 $TMP 안이다. 실제 ~/.claude 를 읽지 않는다(CLAUDE_CONDUCTOR_CONFIG 로 돌린다).
printf '\n[catalog-card] 학습 카드 검사 — 열쇠 줄 · 작업 요약 · 개념 블록 · 내 한 줄 · 설정 칸 읽기\n'
_cc_d="$TMP/_cc_"; rm -rf "$_cc_d"; mkdir -p "$_cc_d"
_cc_py="$PLUGIN/scripts/catalog_card.py"

# 카드 파일 만들기: $1 경우 이름, 나머지는 바꿀 것(key=value 또는 줄 바꾸기 지시). 기본 카드는 꼴대로 쓴 sdd 카드다.
_cc_make() {
  python3 - "$_cc_d/$1.md" "${@:2}" <<'PY'
import sys
out, edits = sys.argv[1], sys.argv[2:]
keys = {"source_kind": "sdd", "repo": "acme/widget", "pr": "12", "issue": "-",
        "session": "widget-abc-verify", "date": "2026-12-17", "harness": "0.78.0", "model": "model-x"}
summary = ["무엇: 위젯 저장을 바꿨다", "왜: 저장이 두 번 됐다", "위험: 낮음 · 사람이 볼 것 0개"]
my_line = "내 한 줄"
subs = []
for e in edits:
    k, _, v = e.partition("=")
    if k == "-key":
        keys.pop(v)
    elif k == "summary":
        summary = v.split("|")
    elif k == "myline":
        my_line = v
    elif k == "sub":   # sub=<바꿀 줄 글자 그대로>|<새 줄>
        subs.append(tuple(v.split("|", 1)))
    else:
        keys[k] = v
fence = "`" * 3
lines = ["보고 앞 글", fence + "text",
         "열쇠 " + " ".join(f"{k}={v}" for k, v in keys.items()),
         "작업 요약", *summary,
         "목적 저장을 한 번만",
         "name      멱등 저장",
         "slug      idempotent-write",
         "form      지식",
         "tech      PostgreSQL [저장소], React [프레임워크 · 라이브러리/FE]",
         "area      데이터, 장애 처리",
         "keywords  upsert, 중복 요청",
         "쉬운 말    같은 요청을 두 번 받아도 한 번만 저장",
         "name      큐 재시도",
         "slug      queue-retry",
         "form      패턴",
         "tech      Kafka [메시징 큐]",
         "area      운영",
         "keywords  재시도",
         "새로 알게 된 것 없음",
         "시행착오 없음",
         my_line,
         fence, "보고 뒤 글"]
for old, new in subs:
    assert lines.count(old) == 1, old
    lines[lines.index(old)] = new
open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
PY
}
_cc_check() { # $1 경우 → 종료 코드. stdout · stderr 는 $_cc_d/<경우>.out · .err
  python3 "$_cc_py" check "$_cc_d/$1.md" >"$_cc_d/$1.out" 2>"$_cc_d/$1.err"; echo $?
}
_cc_line() { cat "$_cc_d/$1.out" "$_cc_d/$1.err" 2>/dev/null | head -c 300 | LC_ALL=C tr '\n' ' '; }

# ── 정상: 꼴대로 쓴 카드 → JSON ──
_cc_make valid
c=$(_cc_check valid)
_cc_j=1
[ "$c" = 0 ] && python3 - "$_cc_d/valid.out" <<'PY' && _cc_j=0
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
assert all(d[k] for k in ("source_kind", "repo", "pr", "issue", "session", "date", "harness", "model")), d
assert d["repo"] == "acme/widget" and d["pr"] == "12" and d["issue"] == "-"
assert d["summary"] == ["무엇: 위젯 저장을 바꿨다", "왜: 저장이 두 번 됐다", "위험: 낮음 · 사람이 볼 것 0개"], d["summary"]
c1, c2 = d["concepts"]
assert c1["name"] == "멱등 저장" and c1["slug"] == "idempotent-write", c1
assert c1["tech"] == ["PostgreSQL", "React"] and c1["category"] == ["저장소", "프레임워크 · 라이브러리/FE"], c1
assert c1["area"] == ["데이터", "장애 처리"] and c1["keywords"] == ["upsert", "중복 요청"], c1
assert c2["tech"] == ["Kafka"] and c2["category"] == ["메시징 큐"], c2
assert d["new"]["category"] == ["메시징 큐"] and d["new"]["area"] == [] and d["new"]["source_kind"] == [], d["new"]
PY
[ "$c" = 0 ] && [ "$_cc_j" = 0 ] \
  && ok "cc-valid-card-json — 꼴대로 쓴 카드는 종료 0, JSON에 열쇠 · 작업 요약 · 개념 블록(tech · category 짝) · 목록 밖 카테고리가 new에(AC-1)" \
  || bad "cc-valid-card-json" "exit=$c [$(_cc_line valid)]"

# ── 비정상 입력: 열쇠 줄 ──
_cc_make nomodel -key=model
c=$(_cc_check nomodel)
[ "$c" = 1 ] && grep -q '^card: .*model' "$_cc_d/nomodel.out" \
  && ok "cc-missing-key-model — 열쇠 줄에 model이 없으면 종료 1, card: 줄에 model(AC-2)" \
  || bad "cc-missing-key-model" "exit=$c [$(_cc_line nomodel)]"

_cc_make noowner repo=widget
c=$(_cc_check noowner)
[ "$c" = 1 ] && grep -q '^card: .*repo' "$_cc_d/noowner.out" \
  && ok "cc-repo-no-owner — repo가 owner/name 꼴이 아니면 종료 1, card: 줄에 repo(AC-2)" \
  || bad "cc-repo-no-owner" "exit=$c [$(_cc_line noowner)]"

_cc_make sshrepo "repo=git@github.com:acme/widget"
c=$(_cc_check sshrepo)
[ "$c" = 1 ] && grep -q '^card: .*repo' "$_cc_d/sshrepo.out" \
  && ok "cc-repo-ssh-form — SSH 원격 주소 꼴 repo(git@github.com:acme/widget)는 종료 1, card: 줄에 repo(리뷰 fc07928-2)" \
  || bad "cc-repo-ssh-form" "exit=$c [$(_cc_line sshrepo)]"

_cc_make dotgit "repo=acme/widget.git"
c=$(_cc_check dotgit)
[ "$c" = 1 ] && grep -q '^card: .*repo' "$_cc_d/dotgit.out" \
  && ok "cc-repo-dot-git — repo 끝이 .git이면 종료 1, card: 줄에 repo(리뷰 e3868fb 🟢)" \
  || bad "cc-repo-dot-git" "exit=$c [$(_cc_line dotgit)]"

_cc_make nosrc -key=source_kind
c=$(_cc_check nosrc)
[ "$c" = 1 ] && grep -q '^card: .*source_kind' "$_cc_d/nosrc.out" \
  && ok "cc-missing-source-kind — source_kind가 없으면 종료 1, card: 줄에 source_kind(AC-6)" \
  || bad "cc-missing-source-kind" "exit=$c [$(_cc_line nosrc)]"

printf '보고만 있고 카드는 없다\n```text\n카드 아님\n```\n' > "$_cc_d/nocard.md"
c=$(_cc_check nocard)
[ "$c" = 2 ] && [ "$(wc -l < "$_cc_d/nocard.err" | tr -d ' ')" = 1 ] && grep -q '카드' "$_cc_d/nocard.err" \
  && ok "cc-no-card-exit2 — 첫 줄이 「열쇠 」인 코드 블록이 없으면 종료 2와 「카드」가 든 stderr 한 줄" \
  || bad "cc-no-card-exit2" "exit=$c [$(_cc_line nocard)]"

# ── 실패 경로: 조사 트랙이 본 실제 어긋남 ──
_cc_make sameabove "summary=위 세 줄 그대로"
c=$(_cc_check sameabove)
[ "$c" = 1 ] && grep -q '^card: .*작업 요약' "$_cc_d/sameabove.out" \
  && ok "cc-summary-same-as-above — 작업 요약이 「위 세 줄 그대로」면 종료 1, card: 줄에 작업 요약(AC-3)" \
  || bad "cc-summary-same-as-above" "exit=$c [$(_cc_line sameabove)]"

_cc_make myline "myline=내 한 줄 이건 AI가 채움"
c=$(_cc_check myline)
[ "$c" = 1 ] && grep -q '^card: .*내 한 줄' "$_cc_d/myline.out" \
  && ok "cc-my-line-filled — 「내 한 줄」이 채워져 있으면 종료 1, card: 줄에 내 한 줄(AC-4)" \
  || bad "cc-my-line-filled" "exit=$c [$(_cc_line myline)]"

# 실패를 통과로: 둘째 개념의 name 줄이 빠지면 뒤 칸이 앞 개념을 덮는다(리뷰 fc07928-1)
_cc_make noname2 "sub=name      큐 재시도|이름      큐 재시도"
c=$(_cc_check noname2)
[ "$c" = 1 ] && grep -q '^card: .*slug' "$_cc_d/noname2.out" \
  && ok "cc-block-field-twice — name 줄이 빠져 한 개념 블록에 slug · tech 칸이 두 번 나오면 종료 1, card: 줄에 slug(리뷰 fc07928-1)" \
  || bad "cc-block-field-twice" "exit=$c [$(_cc_line noname2)]"

_cc_make noname1 "sub=name      멱등 저장|이름      멱등 저장"
c=$(_cc_check noname1)
[ "$c" = 1 ] && grep -q '^card: .*name' "$_cc_d/noname1.out" \
  && ok "cc-first-block-no-name — 첫 개념의 name 줄이 빠져 블록 앞에 칸이 나오면 종료 1, card: 줄에 name(리뷰 e3868fb-1)" \
  || bad "cc-first-block-no-name" "exit=$c [$(_cc_line noname1)]"

_cc_make sumhead "summary=slug 꼴이 틀린 카드를 검사가 거른다|tech 칸 꼬리표를 받게 했다|위험: 낮음 · 사람이 볼 것 0개"
c=$(_cc_check sumhead)
[ "$c" = 0 ] \
  && ok "cc-summary-field-word-pass — 작업 요약 줄이 slug · tech 낱말로 시작해도 맞는 카드는 종료 0(리뷰 86c35d7-1)" \
  || bad "cc-summary-field-word-pass" "exit=$c [$(_cc_line sumhead)]"

_cc_make emptyname "sub=name      멱등 저장|name" "sub=tech      PostgreSQL [저장소], React [프레임워크 · 라이브러리/FE]|tech      ,"
c=$(_cc_check emptyname)
[ "$c" = 1 ] && grep -q '^card: .*name' "$_cc_d/emptyname.out" && grep -q '^card: .*tech' "$_cc_d/emptyname.out" \
  && ok "cc-empty-name-tech — name 값이 비거나 tech가 쉼표뿐이면 종료 1, card: 줄에 name · tech(리뷰 fc07928-1)" \
  || bad "cc-empty-name-tech" "exit=$c [$(_cc_line emptyname)]"

# ── 빈 값 · 경계: 분석 스킬 카드 ──
_cc_make tut source_kind=tutorial pr=- issue=- "summary=레포 widget · 시작 커밋 abc1234 · 학습용 · 제품 재료 0"
c=$(_cc_check tut)
[ "$c" = 0 ] \
  && ok "cc-analysis-card-dash-pass — source_kind=tutorial · pr=- · issue=- · 작업 요약 한 줄이면 종료 0(AC-6)" \
  || bad "cc-analysis-card-dash-pass" "exit=$c [$(_cc_line tut)]"

_cc_make bug source_kind=bug-cause pr=- "summary=원인 한 줄"
c=$(_cc_check bug)
[ "$c" = 0 ] && python3 -c 'import json,sys; d=json.load(open(sys.argv[1],encoding="utf-8")); assert d["new"]["source_kind"]==["bug-cause"], d["new"]' "$_cc_d/bug.out" \
  && ok "cc-unknown-source-kind-new — 목록 밖 source_kind(bug-cause)는 종료 0, new.source_kind에 그 값(AC-6)" \
  || bad "cc-unknown-source-kind-new" "exit=$c [$(_cc_line bug)]"

# ── 정상: 입구 카드 source_kind 다섯은 목록에 있다(ADR-067, cin AC-1) ──
_cc_fail=""
for _cc_k in review design adr pitfall root-cause; do
  _cc_make "entry-$_cc_k" "source_kind=$_cc_k" "summary=입구 카드 작업 요약 한 줄"
  c=$(_cc_check "entry-$_cc_k")
  [ "$c" = 0 ] && python3 -c 'import json,sys; d=json.load(open(sys.argv[1],encoding="utf-8")); assert d["new"]["source_kind"]==[], d["new"]' "$_cc_d/entry-$_cc_k.out" 2>/dev/null \
    || _cc_fail="$_cc_fail $_cc_k(exit=$c)"
done
[ -z "$_cc_fail" ] \
  && ok "cc-entry-source-kinds-known — 입구 source_kind 다섯(review · design · adr · pitfall · root-cause)은 작업 요약 한 줄 카드가 종료 0, new.source_kind가 비었다(cin AC-1)" \
  || bad "cc-entry-source-kinds-known" "$_cc_fail"

# ── 개념 종류(ADR-068) ──
_cc_make formok
c=$(_cc_check formok)
[ "$c" = 0 ] && python3 -c 'import json,sys; d=json.load(open(sys.argv[1],encoding="utf-8")); assert [x.get("form") for x in d["concepts"]]==["지식","패턴"], d["concepts"]' "$_cc_d/formok.out" 2>/dev/null \
  && ok "cc-form-in-json — form이 지식 · 패턴인 카드는 종료 0, JSON의 개념마다 그 값이 있다(ckp AC-1)" \
  || bad "cc-form-in-json" "exit=$c [$(_cc_line formok)]"

_cc_make noform "sub=form      패턴|쉬운 말    실패하면 다시 넣는다"
c=$(_cc_check noform)
[ "$c" = 1 ] && grep -q '^card: .*큐 재시도.*form' "$_cc_d/noform.out" \
  && ok "cc-form-missing — form 줄이 없는 개념이 있으면 종료 1, card: 줄에 그 개념과 form(ckp AC-2)" \
  || bad "cc-form-missing" "exit=$c [$(_cc_line noform)]"

_cc_make badform "sub=form      지식|form      기술"
c=$(_cc_check badform)
[ "$c" = 1 ] && grep -q '^card: .*멱등 저장.*form' "$_cc_d/badform.out" \
  && ok "cc-form-unknown-value — form 값이 지식 · 패턴 밖이면 종료 1, card: 줄에 그 개념과 form(ckp AC-2)" \
  || bad "cc-form-unknown-value" "exit=$c [$(_cc_line badform)]"

# ── 설정 칸 읽기(to <카드>) ──
_cc_make tocard
printf '{"seat": "x", "secondBrain": {"path": "y", "session": "store-a"}}\n' > "$_cc_d/conf-ok.json"
o=$(CLAUDE_CONDUCTOR_CONFIG="$_cc_d/conf-ok.json" python3 "$_cc_py" to "$_cc_d/tocard.md" 2>"$_cc_d/to-ok.err"); c=$?
[ "$c" = 0 ] && [ "$o" = "store-a" ] \
  && ok "cc-to-reads-setting — 설정에 secondBrain.session이 있으면 그 이름 한 줄과 종료 0(AC-9)" \
  || bad "cc-to-reads-setting" "exit=$c out=[$o]"

printf '{"seat": "x", "secondBrain": {"path": "y"}}\n' > "$_cc_d/conf-no.json"
CLAUDE_CONDUCTOR_CONFIG="$_cc_d/conf-no.json" python3 "$_cc_py" to "$_cc_d/tocard.md" >"$_cc_d/to-no.out" 2>"$_cc_d/to-no.err"; c1=$?
CLAUDE_CONDUCTOR_CONFIG="$_cc_d/없는-설정.json" python3 "$_cc_py" to "$_cc_d/tocard.md" >"$_cc_d/to-none.out" 2>"$_cc_d/to-none.err"; c2=$?
[ "$c1" = 1 ] && [ -s "$_cc_d/to-no.err" ] && [ ! -s "$_cc_d/to-no.out" ] && [ "$c2" = 1 ] && [ -s "$_cc_d/to-none.err" ] \
  && ok "cc-to-no-setting — 칸이 없거나 설정 파일이 없으면 종료 1과 stderr 이유 한 줄, stdout 비었음(AC-9)" \
  || bad "cc-to-no-setting" "칸 없음=$c1 파일 없음=$c2 err=[$(head -c 200 "$_cc_d/to-no.err")]"

# ── 모으지 않는 레포(skipRepos, hfp ADR-069 결정 5) ──
_cc_to() { # $1 경우  $2 secondBrain JSON  $3 카드 파일 → 종료 코드. stdout · stderr 는 $_cc_d/<경우>.out · .err
  printf '{"seat": "x", "secondBrain": %s}\n' "$2" > "$_cc_d/to-$1.json"
  CLAUDE_CONDUCTOR_CONFIG="$_cc_d/to-$1.json" python3 "$_cc_py" to "$3" >"$_cc_d/$1.out" 2>"$_cc_d/$1.err"; echo $?
}
_cc_make skipcard "repo=Acme/Dotfiles"
c1=$(_cc_to sk-none '{"session": "store-a"}' "$_cc_d/skipcard.md")
c2=$(_cc_to sk-empty '{"session": "store-a", "skipRepos": []}' "$_cc_d/skipcard.md")
c3=$(_cc_to sk-other '{"session": "store-a", "skipRepos": ["acme/widget", "other/dotfiles"]}' "$_cc_d/skipcard.md")
[ "$c1" = 0 ] && [ "$c2" = 0 ] && [ "$c3" = 0 ] \
  && [ "$(cat "$_cc_d/sk-none.out")" = store-a ] && [ "$(cat "$_cc_d/sk-empty.out")" = store-a ] && [ "$(cat "$_cc_d/sk-other.out")" = store-a ] \
  && ok "cc-to-skip-empty-sends — skipRepos 가 없거나 [] 이거나 다른 레포만이면 세션 이름과 종료 0(AC-10)" \
  || bad "cc-to-skip-empty-sends" "없음=$c1 빈=$c2 다른=$c3 err=[$(head -c 200 "$_cc_d/sk-other.err")]"

c1=$(_cc_to sk-str '{"session": "store-a", "skipRepos": "acme/dotfiles"}' "$_cc_d/skipcard.md")
c2=$(_cc_to sk-num '{"session": "store-a", "skipRepos": [1]}' "$_cc_d/skipcard.md")
c3=$(_cc_to sk-bare '{"session": "store-a", "skipRepos": ["dotfiles"]}' "$_cc_d/skipcard.md")
_cc_bad_shape() { [ "$2" = 1 ] && [ ! -s "$_cc_d/$1.out" ] && grep -q 'secondBrain.skipRepos 꼴이 틀림' "$_cc_d/$1.err"; }
_cc_bad_shape sk-str "$c1" && _cc_bad_shape sk-num "$c2" && _cc_bad_shape sk-bare "$c3" \
  && ok "cc-to-skip-bad-shape — skipRepos 가 문자열 · 숫자 항목 · owner 없는 이름이면 종료 1 「꼴이 틀림」, stdout 비었음(AC-11)" \
  || bad "cc-to-skip-bad-shape" "문자열=$c1 숫자=$c2 이름만=$c3 err=[$(head -c 200 "$_cc_d/sk-bare.err")]"

c=$(_cc_to sk-listed '{"session": "store-a", "skipRepos": ["acme/dotfiles"]}' "$_cc_d/skipcard.md")
[ "$c" = 1 ] && [ ! -s "$_cc_d/sk-listed.out" ] && grep -q '모으지 않는 레포' "$_cc_d/sk-listed.err" \
  && [ "$(wc -l < "$_cc_d/sk-listed.err" | tr -d ' ')" = 1 ] && ! grep -qi 'dotfiles' "$_cc_d/sk-listed.err" \
  && ok "cc-to-skip-listed — 카드 repo 가 skipRepos 에 있으면(대소문자 무시) 종료 1 · stderr 「모으지 않는 레포」 한 줄(레포 이름 없음) · stdout 비었음(AC-9)" \
  || bad "cc-to-skip-listed" "exit=$c out=[$(cat "$_cc_d/sk-listed.out")] err=[$(head -c 200 "$_cc_d/sk-listed.err")]"

# 리뷰 a7cd876-1: 열쇠 줄에 repo 가 둘이면 어느 쪽을 읽어도 거르기가 비켜 갈 수 있다 → 보내지 않는다
_cc_make dupa "repo=acme/widget repo=acme/dotfiles"
_cc_make dupb "repo=acme/dotfiles repo=acme/widget"
c1=$(_cc_to sk-dupa '{"session": "store-a", "skipRepos": ["acme/dotfiles"]}' "$_cc_d/dupa.md")
c2=$(_cc_to sk-dupb '{"session": "store-a", "skipRepos": ["acme/dotfiles"]}' "$_cc_d/dupb.md")
[ "$c1" = 1 ] && [ ! -s "$_cc_d/sk-dupa.out" ] && [ -s "$_cc_d/sk-dupa.err" ] \
  && [ "$c2" = 1 ] && [ ! -s "$_cc_d/sk-dupb.out" ] && [ -s "$_cc_d/sk-dupb.err" ] \
  && ok "cc-to-dup-repo-key — 열쇠 줄에 repo 가 두 번이면 순서와 상관없이 종료 1 · stdout 비었음(보내지 않음, 리뷰 a7cd876-1)" \
  || bad "cc-to-dup-repo-key" "앞뒤=$c1 뒤앞=$c2 out=[$(cat "$_cc_d/sk-dupa.out" "$_cc_d/sk-dupb.out")]"

# 리뷰 a7cd876-2: 카드 repo 로는 못 쓰는 꼴(.git 꼬리 · . · .. 조각)은 skipRepos 에서도 꼴이 틀림이다
c1=$(_cc_to sk-dotgit '{"session": "store-a", "skipRepos": ["acme/dotfiles.git"]}' "$_cc_d/skipcard.md")
c2=$(_cc_to sk-dotdot '{"session": "store-a", "skipRepos": ["../dotfiles"]}' "$_cc_d/skipcard.md")
_cc_bad_shape sk-dotgit "$c1" && _cc_bad_shape sk-dotdot "$c2" \
  && ok "cc-to-skip-bad-shape-dotgit — skipRepos 항목이 .git 꼬리 · .. 조각이면 카드 repo 처럼 종료 1 「꼴이 틀림」(리뷰 a7cd876-2)" \
  || bad "cc-to-skip-bad-shape-dotgit" ".git=$c1 ..=$c2 err=[$(head -c 200 "$_cc_d/sk-dotgit.err")]"

printf '카드 없는 글\n' > "$_cc_d/nocard.md"
CLAUDE_CONDUCTOR_CONFIG="$_cc_d/conf-ok.json" python3 "$_cc_py" to >"$_cc_d/to-noarg.out" 2>"$_cc_d/to-noarg.err"; c1=$?
c2=$(_cc_to sk-nocard '{"session": "store-a"}' "$_cc_d/nocard.md")
[ "$c1" = 2 ] && [ ! -s "$_cc_d/to-noarg.out" ] && [ "$c2" = 2 ] && [ ! -s "$_cc_d/sk-nocard.out" ] \
  && ok "cc-to-needs-card — 카드 파일 없이 부르거나 카드가 없는 글이면 종료 2, stdout 비었음" \
  || bad "cc-to-needs-card" "인자 없음=$c1 카드 없음=$c2"

_cc_ll="$PLUGIN/docs/learning-level.md"; _cc_seat="$PLUGIN/skills/conductor/references/seat.md"
_cc_send=$(awk '/^## 보내기/{f=1;next} /^## /{f=0} f' "$_cc_ll")
printf '%s\n' "$_cc_send" | grep -qE 'catalog_card\.py" to <파일>' \
  && printf '%s\n' "$_cc_send" | grep -q '카드 저장소로 못 보냄: 모으지 않는 레포' \
  && ! printf '%s\n' "$_cc_send" | grep -qE 'catalog_card\.py" to`' \
  && grep -q 'skipRepos' "$_cc_seat" && grep -q 'secondBrain.skipRepos' "$_cc_seat" \
  && ok "cc-doc-send-uses-card — 보내기 절이 「to <파일>」과 「모으지 않는 레포」 결과 줄을 쓰고, seat.md 설정 꼴에 skipRepos 칸과 뜻이 있다(AC-12)" \
  || bad "cc-doc-send-uses-card" "learning-level.md 보내기 절 또는 seat.md 에 새 꼴이 없다"

# ── 이미 쓰인 개념 이름(names, ADR-068) ──
# 가짜 저장소: 깊이가 다른 허브 둘의 catalog/ 와, 나오면 안 되는 자리들. 이름 no-* 는 하나도 나오면 안 된다
_cc_st="$_cc_d/store"; mkdir -p "$_cc_st/hubs/a/catalog/mine" "$_cc_st/hubs/group/b/catalog" "$_cc_st/hubs/a/notes" "$_cc_st/other/catalog" "$_cc_d/outside/catalog"
_cc_entry() { # $1 파일  $2 tags 줄(들)  $3 slug  $4 표시 이름 → 개념 하나짜리 카드. 본문에도 slug 줄을 둔다
  printf -- '---\n%s\nsource_kind: sdd\nrepo: acme/widget\nconcepts:\n  - name: %s\n    slug: %s\n    tech: [PostgreSQL]\n    area: [데이터]\ndate: 2026-12-17\n---\nconcepts:\n  - name: 본문 개념\n    slug: no-body\n' "$2" "$4" "$3" > "$1"
}
_cc_entry "$_cc_st/hubs/a/catalog/one.md" 'tags: [kind/catalog-entry, topic/x]' queue-retry '큐 재시도'
printf -- '---\ntags:\n  - topic/y\n  - kind/catalog-entry\nconcepts:\n  - name: "멱등 저장"\n    slug: idempotent-write\n    tech: [PostgreSQL]\n  - name: 큐 다시 넣기\n    slug: queue-retry\n    tech: [Kafka]\n---\n본문\n' > "$_cc_st/hubs/group/b/catalog/two.md"
_cc_entry "$_cc_st/hubs/a/catalog/index.md" 'tags: [kind/rule]' no-tag '태그 없음'
_cc_entry "$_cc_st/hubs/a/catalog/mine/sub.md" 'tags: [kind/catalog-entry]' no-subfolder '하위 폴더'
_cc_entry "$_cc_st/hubs/a/notes/note.md" 'tags: [kind/catalog-entry]' no-other-folder '다른 폴더'
_cc_entry "$_cc_st/other/catalog/o.md" 'tags: [kind/catalog-entry]' no-outside-pattern '패턴 밖'
_cc_entry "$_cc_d/outside/catalog/x.md" 'tags: [kind/catalog-entry]' no-outside-store '저장소 밖'
_cc_names() { # $1 경우  $2 secondBrain JSON → 종료 코드
  printf '{"seat": "x", "secondBrain": %s}\n' "$2" > "$_cc_d/nm-$1.json"
  CLAUDE_CONDUCTOR_CONFIG="$_cc_d/nm-$1.json" python3 "$_cc_py" names >"$_cc_d/$1.out" 2>"$_cc_d/$1.err"; echo $?
}
_cc_quiet_fail() { # $1 경우  $2 종료 코드 → 종료 1 · stdout 빔 · stderr 한 줄 · 저장소 경로 없음
  [ "$2" = 1 ] && [ ! -s "$_cc_d/$1.out" ] && [ "$(wc -l < "$_cc_d/$1.err" | tr -d ' ')" = 1 ] && ! grep -qF "$_cc_d" "$_cc_d/$1.err"
}

c=$(_cc_names nm-ok "{\"path\": \"$_cc_st\", \"catalog\": \"hubs/**/catalog\"}")
python3 - "$_cc_d/nm-ok.out" <<'PY' && _cc_j=0 || _cc_j=1
import sys
got = open(sys.argv[1], encoding="utf-8").read().splitlines()
assert [l.split("\t")[0] for l in got] == ["idempotent-write", "queue-retry"], got
assert got[0] == "idempotent-write\t멱등 저장", got
assert got[1].split("\t")[1] in ("큐 재시도", "큐 다시 넣기"), got
PY
[ "$c" = 0 ] && [ "$_cc_j" = 0 ] \
  && ok "cc-names-lists-concepts — 깊이가 다른 두 카탈로그의 카드 머리말 개념만 slug<탭>이름으로 겹치지 않게 나온다. 본문 · 태그 없는 파일 · 하위 폴더 · 패턴 밖은 없다(ckp AC-3)" \
  || bad "cc-names-lists-concepts" "exit=$c [$(_cc_line nm-ok)]"

mkdir -p "$_cc_d/store0/hubs/a/catalog"; _cc_entry "$_cc_d/store0/hubs/a/catalog/index.md" 'tags: [kind/rule]' no-tag '태그 없음'
c=$(_cc_names nm-empty "{\"path\": \"$_cc_d/store0\", \"catalog\": \"hubs/**/catalog\"}")
_cc_quiet_fail nm-empty "$c" \
  && ok "cc-names-empty-exit1 — 카드가 없어 이름이 0개면 종료 1, stderr 이유 한 줄, stdout 비었다(ckp AC-4)" \
  || bad "cc-names-empty-exit1" "exit=$c [$(_cc_line nm-empty)]"

# 저장소 밖: 절대 경로 · `..` · 밖을 가리키는 링크 폴더와 링크 카드
mkdir -p "$_cc_d/store1/hubs/a" "$_cc_d/store1/hubs/b/catalog"
ln -s "$_cc_d/outside/catalog" "$_cc_d/store1/hubs/a/catalog"
ln -s "$_cc_d/outside/catalog/x.md" "$_cc_d/store1/hubs/b/catalog/x.md"
c1=$(_cc_names nm-abs "{\"path\": \"$_cc_d/store1\", \"catalog\": \"$_cc_d/outside/catalog\"}")
c2=$(_cc_names nm-up "{\"path\": \"$_cc_d/store1\", \"catalog\": \"../outside/catalog\"}")
c3=$(_cc_names nm-link "{\"path\": \"$_cc_d/store1\", \"catalog\": \"hubs/*/catalog\"}")
_cc_quiet_fail nm-abs "$c1" && _cc_quiet_fail nm-up "$c2" && _cc_quiet_fail nm-link "$c3" \
  && ok "cc-names-outside-store — 절대 경로 · .. 패턴과 저장소 밖을 가리키는 링크 폴더 · 링크 카드는 읽지 않고 종료 1(ckp AC-4)" \
  || bad "cc-names-outside-store" "절대=$c1 위로=$c2 링크=$c3 [$(_cc_line nm-link)]"

c1=$(_cc_names nm-nokey "{\"path\": \"$_cc_st\", \"session\": \"store-a\"}")
c2=$(_cc_names nm-nodir "{\"path\": \"$_cc_st\", \"catalog\": \"hubs/**/없는-폴더\"}")
c3=$(_cc_names nm-nostore "{\"path\": \"$_cc_d/없는-저장소\", \"catalog\": \"hubs/**/catalog\"}")
CLAUDE_CONDUCTOR_CONFIG="$_cc_d/없는-설정.json" python3 "$_cc_py" names >"$_cc_d/nm-nofile.out" 2>"$_cc_d/nm-nofile.err"; c4=$?
_cc_quiet_fail nm-nokey "$c1" && _cc_quiet_fail nm-nodir "$c2" && _cc_quiet_fail nm-nostore "$c3" && _cc_quiet_fail nm-nofile "$c4" \
  && ok "cc-names-no-setting — catalog 칸 · 맞는 폴더 · 저장소 폴더 · 설정 파일이 없으면 종료 1, stderr 이유 한 줄에 경로 없음, stdout 비었다(ckp AC-4)" \
  || bad "cc-names-no-setting" "칸=$c1 폴더=$c2 저장소=$c3 파일=$c4 err=[$(head -c 200 "$_cc_d/nm-nofile.err")]"

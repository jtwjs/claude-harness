# 스택 팩 템플릿 배치 — 옮김표 · 판정표 · paths: · 이름 겹침 · 장부 틀 자리(ADR-032 D1 · D2, ADR-052 D1~D4, ADR-055 D1 · D6). test.sh 가 source 한다.
# 옮김표가 가리키는 파일이 없으면 업그레이드에서 레포가 고친 규칙이 옮길 곳을 잃는다(「필요한 테스트」 (나)).
# 옛 프론트 팩 id 둘과 옛 규칙 경로 일곱은 bf00d40, 옛 백엔드 팩 id 둘과 옛 규칙 경로 여섯은 2141362 기준이다. 파이썬이 결과를 줄마다 OK · BAD 로 내고 셸이 ok · bad 로 옮긴다.
printf '\n[stack-packs] 스택 팩 배치 — 옮김표 · 판정표 · paths: · 이름 겹침\n'
_sp_out="$TMP/_sp_out"
python3 - "$PLUGIN/templates" >"$_sp_out" 2>&1 <<'PY'
import re
import sys
from pathlib import Path

T = Path(sys.argv[1])
S = T / "stacks"
OLD_IDS = {"nextjs", "react-vite", "kotlin-spring", "nestjs"}
OLD_RULES = {
    "stacks/nextjs/rules/nextjs.md", "stacks/nextjs/rules/e2e.md",
    "stacks/react-vite/rules/bundle.md", "stacks/react-vite/rules/e2e.md",
    "stacks/react-vite/rules/fsd.md", "stacks/react-vite/rules/testing-fe.md",
    ".claude/rules/react-components.md",
    "stacks/kotlin-spring/rules/api.md", "stacks/kotlin-spring/rules/db.md",
    "stacks/kotlin-spring/rules/domain.md", "stacks/kotlin-spring/rules/kotlin.md",
    "stacks/kotlin-spring/rules/service.md", "stacks/nestjs/rules/domain.md",
}


def res(ok, name, detail=""):
    print(("OK" if ok else "BAD") + "\t" + name + "\t" + detail.replace("\n", " "))


readme = (S / "README.md").read_text(encoding="utf-8")


def section(title):
    m = re.search(r"^## " + re.escape(title) + r"[^\n]*\n(.*?)(?=^## |\Z)", readme, re.M | re.S)
    return m.group(1) if m else ""


def table(text, need):
    """need 머리 칸이 다 든 첫 표 → (머리, 데이터 행 목록)."""
    head, rows = None, []
    for ln in text.splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            if head is not None:
                break
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if head is None:
            if all(n in cells for n in need):
                head = cells
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return head, rows


def tick(c):
    m = re.search(r"`([^`]+)`", c)
    return m.group(1) if m else None


# sp-old-folders-gone
gone = [p for p in ("stacks/nextjs", "stacks/react-vite", "stacks/kotlin-spring", "stacks/nestjs",
                    ".claude/rules/react-components.md") if (T / p).exists()]
res(not gone, "sp-old-folders-gone 옛 프론트 · 백엔드 팩 폴더 · 공통 react-components.md 가 없다", "남음: " + ", ".join(gone))

# 옮김표
head, rows = table(section("옮김표"), ["종류", "옛", "새"])
mv = []
if head:
    ik, io, inew = head.index("종류"), head.index("옛"), head.index("새")
    mv = [(r[ik], tick(r[io]), tick(r[inew])) for r in rows if len(r) > max(ik, io, inew)]
ids = {o for k, o, _ in mv if k == "팩 id"}
rules = {o for k, o, _ in mv if k == "규칙"}
miss = sorted((OLD_IDS - ids) | (OLD_RULES - rules))
res(bool(mv) and not miss, "sp-move-map-old-complete 옛 팩 id 넷 · 옛 규칙 경로 열셋이 옮김표에 다 있다",
    ("옮김표 없음 · " if not mv else "") + "빠짐: " + ", ".join(miss))
bad_t = []
for k, o, n in mv:
    if not n:
        bad_t.append(f"{o} → (새 경로 없음)")
    elif k == "팩 id" and not (S / n / "pack.md").is_file():
        bad_t.append(f"{o} → stacks/{n}/pack.md")
    elif k == "규칙" and not (T / n).is_file():
        bad_t.append(f"{o} → {n}")
res(bool(mv) and not bad_t, "sp-move-map-targets 옮김표의 새 경로 · 새 팩 id 폴더가 다 있다",
    ("옮김표 없음 · " if not mv else "") + "; ".join(bad_t))

# 같은 이름 짝 — 레포 사본은 옛 파일 이름 그대로라, 새 자리에 같은 이름이 없으면 3방향 diff 짝을 잃는다(ADR-052 D3).
no_pair = sorted(o for o in rules if o and not any(
    k == "규칙" and oo == o and n and Path(n).name == Path(o).name for k, oo, n in mv))
res(bool(mv) and not no_pair, "sp-move-map-same-name 옮김표 옛 규칙마다 같은 파일 이름의 새 자리 행이 있다",
    ("옮김표 없음 · " if not mv else "") + "짝 없음: " + ", ".join(no_pair))

# 판정표
head, rows = table(section("판정"), ["팩"])
packs = []
if head:
    ip = head.index("팩")
    packs = [tick(r[ip]).rstrip("/") for r in rows if len(r) > ip and tick(r[ip])]
bad_p = [p for p in packs if not (S / p / "pack.md").is_file() or not list((S / p / "rules").glob("*.md"))]
need_fe = sorted({"fe/nextjs", "fe/react-vite", "be/kotlin-spring", "be/nestjs"} - set(packs))
res(bool(packs) and not bad_p and not need_fe,
    "sp-judge-table-packs 판정표 팩마다 pack.md · rules/, 프론트 fe/nextjs · fe/react-vite, 백엔드 be/kotlin-spring · be/nestjs",
    "pack.md 또는 rules 없음: " + ", ".join(bad_p) + " · 판정표에 없음: " + ", ".join(need_fe))

# paths:
all_rules = sorted(S.glob("**/rules/*.md"))
fe_rules = [p for p in all_rules if p.relative_to(S).parts[0] == "fe"]


def has_paths(p):
    t = p.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    return bool(m and re.search(r"^paths:", m.group(1), re.M))


no_paths = [str(p.relative_to(S)) for p in all_rules if not has_paths(p)]
res(bool(fe_rules) and not no_paths, "sp-paths-frontmatter fe/ 아래 규칙이 1개 이상이고 모든 팩 규칙에 paths: 가 있다",
    ("fe/ 규칙 없음 · " if not fe_rules else "") + "paths 없음: " + ", ".join(no_paths))
be_common = sorted((S / "be/rules").glob("*.md")) if (S / "be/rules").is_dir() else []
be_stacks = [d for d in sorted((S / "be").glob("*")) if (d / "pack.md").is_file()] if (S / "be").is_dir() else []
be_empty = [d.name for d in be_stacks if not list((d / "rules").glob("*.md"))]
be_no_paths = [str(p.relative_to(S)) for p in be_common if not has_paths(p)]
res(bool(be_common) and bool(be_stacks) and not be_empty and not be_no_paths,
    "sp-be-paths-frontmatter be/rules 공통 규칙과 be 스택 층 규칙이 1개 이상이고 공통 규칙에 paths: 가 있다",
    ("be/rules 없음 · " if not be_common else "") + ("be 스택 층 없음 · " if not be_stacks else "")
    + "rules 빈 스택: " + ", ".join(be_empty) + " · paths 없음: " + ", ".join(be_no_paths))

# 이름 겹침 — 층(fe · be)의 스택 층마다 템플릿 공통 규칙 + 층 공통 rules + 그 스택 규칙
common = [p.name for p in (T / ".claude/rules").glob("*.md")]
dups, missing = [], []
for layer in ("fe", "be"):
    lc = [p.name for p in (S / layer / "rules").glob("*.md")]
    st = [d for d in sorted((S / layer).glob("*")) if (d / "pack.md").is_file()] if (S / layer).is_dir() else []
    if not (st and lc):
        missing.append(layer)
    for d in st:
        names = common + lc + [p.name for p in (d / "rules").glob("*.md")]
        dups += [f"{layer}/{d.name}: {n}" for n in sorted({n for n in names if names.count(n) > 1})]
res(not missing and not dups,
    "sp-name-unique 층(fe · be) 스택 층마다 공통 규칙 · 층 공통 rules · 스택 규칙 이름이 안 겹친다",
    ("스택 층 · 층 공통 rules 없음: " + ", ".join(missing) + " · " if missing else "") + "겹침: " + ", ".join(dups))

# 장부 틀 — rules/ 안에 있으면 업그레이드 3방향 diff가 채운 장부를 빈 틀로 덮는다(ADR-032 D2).
# 이름이 규칙과 겹치면 레포 .claude/rules/ 에 복사할 때 한쪽이 다른 쪽을 덮는다.
ledger = S / "fe/ledger/frontend.md"
res(ledger.is_file() and has_paths(ledger), "sp-ledger-template-exists fe/ledger/frontend.md 가 있고 frontmatter에 paths: 자리가 있다",
    "없음" if not ledger.is_file() else "paths 없음")
in_rules = sorted(str(p.relative_to(T)) for p in T.glob("**/rules/frontend*.md"))
res(ledger.is_file() and not in_rules, "sp-ledger-outside-rules 장부 틀이 있고 어느 rules/ 폴더에도 frontend*.md 가 없다",
    ("장부 틀 없음 · " if not ledger.is_file() else "") + "rules 안: " + ", ".join(in_rules))
ledgers = sorted(p.name for p in (S / "fe/ledger").glob("frontend*.md")) if (S / "fe/ledger").is_dir() else []
rule_names = set(common) | {p.name for p in all_rules}
clash = [n for n in ledgers if n in rule_names]
res(bool(ledgers) and not clash, "sp-ledger-name-unique fe/ledger/frontend*.md 이름이 공통 규칙 · 팩 규칙 이름과 안 겹친다",
    ("장부 틀 없음 · " if not ledgers else "") + "겹침: " + ", ".join(clash))
# 백엔드 장부 틀 세 파일 — rules/ 안에 있으면 업그레이드 3방향 diff가 채운 장부를 빈 틀로 덮는다(ADR-052 D4).
BE_LEDGERS = ("backend.md", "backend-data.md", "backend-ops.md")
be_led = S / "be/ledger"
be_miss = [n for n in BE_LEDGERS if not (be_led / n).is_file() or not has_paths(be_led / n)]
res(not be_miss, "sp-be-ledger-template-exists be/ledger 장부 틀 세 파일이 있고 frontmatter에 paths: 자리가 있다",
    "없거나 paths 없음: " + ", ".join(be_miss))
be_in_rules = sorted(str(p.relative_to(T)) for p in T.glob("**/rules/backend*.md"))
res((be_led / "backend.md").is_file() and not be_in_rules,
    "sp-be-ledger-outside-rules 백엔드 장부 틀이 있고 어느 rules/ 폴더에도 backend*.md 가 없다",
    ("장부 틀 없음 · " if not (be_led / "backend.md").is_file() else "") + "rules 안: " + ", ".join(be_in_rules))
be_names = sorted(p.name for p in be_led.glob("backend*.md")) if be_led.is_dir() else []
be_clash = [n for n in be_names if n in rule_names]
res(bool(be_names) and not be_clash,
    "sp-be-ledger-name-unique be/ledger/backend*.md 이름이 공통 규칙 · 팩 규칙 이름과 안 겹친다",
    ("장부 틀 없음 · " if not be_names else "") + "겹침: " + ", ".join(be_clash))
# 운영 장부 틀 — 팩과 상관없이 모든 레포에 깐다. rules/ 안이면 업그레이드 3방향 diff가 채운 장부를 빈 틀로 덮는다(ADR-055 D1 · D6).
ops_led = S / "ops/ledger/operations.md"
res(ops_led.is_file() and has_paths(ops_led),
    "sp-ops-ledger-template-exists ops/ledger/operations.md 가 있고 frontmatter에 paths: 자리가 있다",
    "없음" if not ops_led.is_file() else "paths 없음")
ops_in_rules = sorted(str(p.relative_to(T)) for p in T.glob("**/rules/operations*.md"))
res(ops_led.is_file() and not ops_in_rules,
    "sp-ops-ledger-outside-rules 운영 장부 틀이 있고 어느 rules/ 폴더에도 operations*.md 가 없다",
    ("장부 틀 없음 · " if not ops_led.is_file() else "") + "rules 안: " + ", ".join(ops_in_rules))
ops_names = sorted(p.name for p in (S / "ops/ledger").glob("operations*.md")) if (S / "ops/ledger").is_dir() else []
ops_clash = [n for n in ops_names if n in rule_names or n in ledgers or n in be_names]
res(bool(ops_names) and not ops_clash,
    "sp-ops-ledger-name-unique ops/ledger/operations*.md 이름이 공통 규칙 · 팩 규칙 · 다른 장부 이름과 안 겹친다",
    ("장부 틀 없음 · " if not ops_names else "") + "겹침: " + ", ".join(ops_clash))
PY
_sp_code=$?
_sp_n=0
while IFS=$'\t' read -r _sp_r _sp_name _sp_d; do
  if [ "$_sp_r" = "OK" ]; then ok "$_sp_name"; _sp_n=$((_sp_n+1))
  elif [ "$_sp_r" = "BAD" ]; then bad "$_sp_name" "$_sp_d"; _sp_n=$((_sp_n+1))
  else bad "stack-packs 출력" "$_sp_r $_sp_name $_sp_d"
  fi
done <"$_sp_out"
[ "$_sp_code" = "0" ] && [ "$_sp_n" -gt 0 ] || bad "stack-packs 실행" "exit=$_sp_code 판정 줄 $_sp_n 개"

# kit 레이아웃 — kits/ 폴더 · kit CI(kits.yml) · dependabot 경로 · 받는 주소 · 테스트 표 고르기(ADR-071 결정 1 · 4 · 5, PRD AC-4 · AC-10). test.sh 가 source 한다.
# kit 빌드는 돌리지 않는다(kit CI 몫). 파이썬이 결과를 줄마다 OK · BAD 로 내고 셸이 ok · bad 로 옮긴다.
printf '\n[kits-layout] kit 레이아웃 — kits/ · kits.yml · dependabot · 받는 주소 · 테스트 표\n'
_kl_out="$TMP/_kl_out"
python3 - "$ROOT" >"$_kl_out" 2>&1 <<'PY'
import re
import sys
from pathlib import Path

R = Path(sys.argv[1])
KITS = {"fullstack", "kotlin-spring", "nextjs", "react-vite"}
# kit CI 잡 → 그 잡이 도는 kit 폴더(stack-kits ci.yml 의 잡 6개 그대로)
JOB_DIRS = {
    "kotlin-spring": "kits/kotlin-spring",
    "nextjs": "kits/nextjs",
    "nextjs-e2e": "kits/nextjs",
    "fullstack-api": "kits/fullstack/apps/api",
    "fullstack-web": "kits/fullstack/apps/web",
    "react-vite": "kits/react-vite",
}


def res(ok, name, detail=""):
    detail = " ".join(str(detail).split()) if not ok else ""   # 한 줄 한 결과 — 줄바꿈 · 탭을 지운다
    print(("OK" if ok else "BAD") + "\t" + name + ("\t" + detail if detail else ""))


def read(p):
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return None


# AC-4 레포 쪽: kits/ 아래 폴더는 kit 넷뿐이다 — 다른 폴더(설계 기록 등)가 있으면 project-new 목록에 kit처럼 섞인다
k = R / "kits"
dirs = sorted(p.name for p in k.iterdir() if p.is_dir()) if k.is_dir() else []
res(set(dirs) == KITS and (k / "README.md").is_file(), "kits-dirs-exact — kits/ 아래 폴더는 kit 넷뿐이고 kits/README.md 가 있다",
    f"폴더={dirs} README={(k / 'README.md').is_file()}")

# kit CI: 잡마다 kits/<kit> 에서 돌고, 경로 값(작업 폴더 · 캐시 · node 버전 · pnpm 파일)은 모두 kits/ 아래다
y = read(R / ".github/workflows/kits.yml")
if y is None:
    res(False, "kits-yml-jobs-per-kit — kit CI 잡이 kit마다 kits/ 아래에서 돈다", "kits.yml 없음")
    res(False, "kits-yml-push-trigger — kit CI는 kits/** · kits.yml 을 바꾼 브랜치 push 에서만 돌고 pull_request 글자가 없다", "kits.yml 없음")
else:
    jobs = {}
    cur = None
    for line in y.splitlines():
        m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line)
        if m:
            cur = m.group(1)
            jobs[cur] = []
            continue
        if cur:
            jobs[cur].append(line)
    bad = []
    for job, d in JOB_DIRS.items():
        body = "\n".join(jobs.get(job, []))
        if not body:
            bad.append(f"{job}:잡 없음")
        elif f"working-directory: {d}" not in body:
            bad.append(f"{job}:작업 폴더가 {d} 아님")
    vals = re.findall(r"(?:working-directory|cache-dependency-path|package_json_file|node-version-file):\s*([^\s,}]+)", y)
    outside = [v for v in vals if not (v == "kits" or v.startswith("kits/"))]
    gate = "\n".join(jobs.get("ci-gate", []))
    need = re.search(r"needs:\s*\[([^\]]*)\]", gate)
    needs = {s.strip() for s in need.group(1).split(",")} if need else set()
    if needs != set(JOB_DIRS):
        bad.append(f"ci-gate needs={sorted(needs)}")
    res(not bad and not outside, "kits-yml-jobs-per-kit — kit CI 잡이 kit마다 kits/ 아래에서 돌고 ci-gate 가 잡 여섯을 모은다",
        f"{bad} kits/ 밖 경로 값={outside}")
    # pull_request 글자가 하나라도 있으면 local_verify.py 가 PR CI가 있다고 보고 local-test 를 안 올린다(ADR-071 결정 5)
    m = re.search(r"^on:[ \t]*\n(.*?)^jobs:", y, re.S | re.M)
    on = "\n".join(l.split("#", 1)[0] for l in m.group(1).splitlines()) if m else ""
    ok = ("pull_request" not in y and re.search(r"^\s+push:", on, re.M) is not None
          and re.search(r"^\s+paths:\s*\[", on, re.M) is not None and "paths-ignore" not in on and "!" not in on
          and "kits/**" in on and ".github/workflows/kits.yml" in on
          and re.search(r"branches:\s*\[\s*[\"']\*\*[\"']\s*\]", on) is not None and "tags" not in on)
    res(ok, "kits-yml-push-trigger — kit CI는 kits/** · kits.yml 을 바꾼 브랜치 push 에서만 돌고 pull_request 글자가 없다",
        f"pull_request 글자={'pull_request' in y} on 블록=[{on.strip()[:200]}]")

# dependabot: 디렉터리는 kits/ 아래(github-actions 만 /)
d = read(R / ".github/dependabot.yml")
want = {"/kits/kotlin-spring", "/kits/nextjs", "/kits/fullstack/apps/api", "/kits/fullstack/apps/web", "/kits/react-vite"}
got = re.findall(r"directory:\s*(\S+)", d or "")
out = [x for x in got if x != "/" and not x.startswith("/kits/")]
res(d is not None and want <= set(got) and not out, "dependabot-dirs-under-kits — dependabot 디렉터리는 kits/ 아래 kit 다섯 곳(github-actions 만 /)",
    f"directory={got}")

# 받는 주소: kit 안내 글의 degit · 태그 확인 줄은 새 주소 · 새 접두다
bad = []
for rel in ("kits/README.md", "kits/react-vite/README.md"):
    t = read(R / rel)
    if t is None:
        bad.append(f"{rel}:없음")
        continue
    if "degit jtwjs/stack-kits" in t or "repos/jtwjs/stack-kits/tags" in t:
        bad.append(f"{rel}:옛 주소 줄")
    if "degit jtwjs/claude-harness/kits/" not in t:
        bad.append(f"{rel}:새 주소 degit 줄 없음")
res(not bad, "kits-readme-new-address — kit 안내 글의 받기 줄은 jtwjs/claude-harness/kits/<kit>#kits-v… 꼴", f"{bad}")
PY
while IFS="$(printf '\t')" read -r _kl_r _kl_n _kl_d; do
  case "$_kl_r" in
    OK) ok "$_kl_n" ;;
    BAD) bad "$_kl_n" "$_kl_d" ;;
    *) bad "kits-layout 검사가 돌지 못했다" "$_kl_r $_kl_n" ;;
  esac
done < "$_kl_out"
# 파이썬이 결과를 덜 내고 끝나면 빠진 케이스가 조용히 사라진다 — 결과 줄은 늘 5개다
_kl_n=$(grep -cE '^(OK|BAD)	' "$_kl_out")
[ "$_kl_n" = 5 ] || bad "kits-layout 결과 줄 수" "5개가 아니라 ${_kl_n}개"

# AC-10: kits/** 만 바꾼 변경은 전부가 아니라 kit 묶음만 고른다 — 실제 테스트 표로 임시 레포에서 고르기만 한다
_kl_g=$(mktemp -d "$TMP/_kl_pick_XXXX")
mkdir -p "$_kl_g/hooks/tests" "$_kl_g/kits/nextjs"
cp "$ROOT/hooks/test-map.tsv" "$_kl_g/hooks/test-map.tsv"
for _kl_f in "$ROOT"/hooks/tests/*; do : > "$_kl_g/hooks/tests/$(basename "$_kl_f")"; done
printf 'a\n' > "$_kl_g/kits/nextjs/x.txt"
(cd "$_kl_g" && git init -q && git add -A && git -c user.email=t@t -c user.name=t commit -q -m init)
printf 'b\n' > "$_kl_g/kits/nextjs/x.txt"
_kl_p=$(cd "$_kl_g" && python3 "$TDIR/test_pick.py" HEAD "$_kl_g/hooks/test-map.tsv" "$_kl_g/hooks/tests" 2>&1)
[ "$_kl_p" = "$(printf 'pick\t바뀐 파일 1개\ntests/kits-layout.sh')" ] \
  && ok "kits-only-change-picks-kits-layout — kits/** 만 바꾸면 테스트 표가 kit 묶음 하나만 고른다(AC-10)" \
  || bad "kits-only-change-picks-kits-layout" "[$(printf '%s' "$_kl_p" | tr '\n' ' ')]"

# 플러그인 글(skills · templates)은 하네스 레포 ADR을 번호만으로 가리키지 않는다. 깐 레포에는 하네스 레포 ADR이 없어서
# 번호만 적으면 그 레포의 ADR로 읽힌다. 같은 실수를 템플릿에서 두 번(0.53.0), 스킬 글에서 한 번 고쳤다
# (docs/kit-rules-2026-12-04/DESIGN-DOC.md 열린 질문 4~6 · AC-1~3). 「필요한 테스트」 (바) 실제로 겪은 문제. test.sh 가 source 한다.
# 잡는 것: 글의 `ADR-<숫자>` 바로 앞에 「하네스 레포 」가 없는 자리. 건너뛰는 것: 한 줄 안 백틱 사이의 예시와
# 주체 값 「트랙, ADR-026」. 못 잡는 것: 번호 꼴이 아닌 가리킴(「결정 31」 · 경로) · 백틱 안에 쓴 하네스 번호 · 이른 번호 겹침(ADR-001 · ADR-006).
printf '\n[adr-prefix] 플러그인 글의 하네스 ADR 번호 앞에는 「하네스 레포」가 있다\n'

_ap_scan() {
  PYTHONIOENCODING=utf-8 python3 - "$@" <<'PY'
import re
import sys
from pathlib import Path

REF = re.compile(r"ADR-\d+(?![0-9A-Za-z])")
PREFIX = "하네스 레포 "
ALLOW = ("「트랙, ADR-026」",)


def code_spans(line):
    spans, i = [], 0
    while True:
        a = line.find("`", i)
        if a < 0:
            return spans
        b = line.find("`", a + 1)
        if b < 0:
            return spans
        spans.append((a, b))
        i = b + 1


for root in sys.argv[1:]:
    base = Path(root)
    for p in sorted(base.rglob("*")):
        if not p.is_file():
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            spans = code_spans(line)
            allowed = [(m.start(), m.end()) for a in ALLOW for m in re.finditer(re.escape(a), line)]
            for m in REF.finditer(line):
                s = m.start()
                if line[:s].endswith(PREFIX):
                    continue
                if any(a < s < b for a, b in spans) or any(a <= s < b for a, b in allowed):
                    continue
                print(f"{p.relative_to(base.parent)}:{n}: {m.group(0)}")
PY
}

# AC-1 실제 플러그인 글 — 스킬 · 템플릿 전체에 「하네스 레포」 없는 번호가 0건
_ap_out=$(_ap_scan "$PLUGIN/skills" "$PLUGIN/templates"); _ap_rc=$?
if [ "$_ap_rc" -ne 0 ]; then
  bad "AC-1 검사가 돌지 못했다" "종료 $_ap_rc"
elif [ -z "$_ap_out" ]; then
  ok "AC-1 skills · templates 의 하네스 ADR 번호는 모두 「하네스 레포」가 붙었다"
else
  bad "AC-1 「하네스 레포」 없는 ADR 번호 $(printf '%s\n' "$_ap_out" | wc -l | tr -d ' ')건" "$(printf '%s\n' "$_ap_out" | head -3 | tr '\n' ' ')"
fi

# AC-2 번호만 적은 줄 하나를 파일:줄로 잡는다
_ap_dir="$TMP/adr-prefix"
mkdir -p "$_ap_dir/bad" "$_ap_dir/good"
printf '근거(ADR-031)\n' > "$_ap_dir/bad/x.md"
_ap_out=$(_ap_scan "$_ap_dir/bad"); _ap_rc=$?
[ "$_ap_rc" -eq 0 ] && [ "$_ap_out" = "bad/x.md:1: ADR-031" ] \
  && ok "AC-2 번호만 적은 줄을 파일:줄로 한 건 잡는다" \
  || bad "AC-2 번호만 적은 줄을 못 잡았다" "종료 $_ap_rc · 출력 [$_ap_out]"

# AC-3 「하네스 레포」가 붙은 번호 · 백틱 안 예시 · 「트랙, ADR-026」은 잡지 않는다
printf '%s\n' '근거(하네스 레포 ADR-031)' '예: `ADR-003(설정 스키마를 blocks 패키지에)`' '결정 주체는 「트랙, ADR-026」' > "$_ap_dir/good/y.md"
_ap_out=$(_ap_scan "$_ap_dir/good"); _ap_rc=$?
[ "$_ap_rc" -eq 0 ] && [ -z "$_ap_out" ] \
  && ok "AC-3 붙은 번호 · 백틱 예시 · 「트랙, ADR-026」은 통과한다" \
  || bad "AC-3 잡지 않아야 할 자리를 잡았다" "종료 $_ap_rc · 출력 [$_ap_out]"

# sdd 첫 진입 묶음 크기 · references 연결(docs/slim-2026-12-06 ADR-046). test.sh 가 source 한다.
# 첫 진입 묶음 = sdd SKILL.md · references/interview.md · 원칙 ask-questions.md · 원칙 INDEX.md. 상한은 UTF-8 글자 수 합 13000.
# 연결: SKILL.md 가 ${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/<이름>.md 꼴로 가리킨 파일이 다 있고, 그 폴더의 .md 가 다 가리켜졌고, 묶음의 참고 문서도 가리켜졌다.
# 진입: SKILL.md ① DESIGN 줄의 「들어갈 때 … 읽」 문장마다 가리킨 참고 문서를 모아 묶음의 참고 문서와 같은지 본다.
#   그 줄의 「들어갈 때」 문장이 늘면 글자 합이 통과해도 실패한다. ① 줄 밖에 진입 읽기를 더하는 것은 이 글자 시험이 못 잡는다.
printf '\n[sdd-entry-size] sdd 첫 진입 묶음 글자 수 · references 연결\n'
_es_dir="$TMP/es"; mkdir -p "$_es_dir"
python3 - "$PLUGIN" >"$_es_dir/out" 2>"$_es_dir/err" <<'PY'
import os
import re
import sys

plugin = sys.argv[1]
limit = 13000
bundle = [
    "skills/sdd/SKILL.md",
    "skills/sdd/references/interview.md",
    "docs/principles/ask-questions.md",
    "docs/principles/INDEX.md",
]

sizes = []
missing = []
for rel in bundle:
    path = os.path.join(plugin, rel)
    if not os.path.isfile(path):
        missing.append(rel)
        continue
    with open(path, encoding="utf-8") as fh:
        sizes.append((rel, len(fh.read())))
total = sum(n for _, n in sizes)
detail = " · ".join("%s %d" % (os.path.basename(rel), n) for rel, n in sizes)
if missing:
    print("SIZE\tbad\t파일 없음: %s · %s" % (", ".join(missing), detail))
elif total > limit:
    print("SIZE\tbad\t합 %d > %d · %s" % (total, limit, detail))
else:
    print("SIZE\tok\t합 %d" % total)

skill = os.path.join(plugin, "skills/sdd/SKILL.md")
text = ""
if os.path.isfile(skill):
    with open(skill, encoding="utf-8") as fh:
        text = fh.read()
pointed = set(re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/skills/sdd/references/([A-Za-z0-9_-]+\.md)", text))
refdir = os.path.join(plugin, "skills/sdd/references")
have = set()
if os.path.isdir(refdir):
    have = {name for name in os.listdir(refdir) if name.endswith(".md")}
need = {os.path.basename(rel) for rel in bundle if rel.startswith("skills/sdd/references/")}
problems = []
if pointed - have:
    problems.append("없는 파일을 가리킴: " + ", ".join(sorted(pointed - have)))
if have - pointed:
    problems.append("가리키지 않은 파일: " + ", ".join(sorted(have - pointed)))
if need - pointed:
    problems.append("첫 진입 묶음인데 SKILL.md가 가리키지 않음: " + ", ".join(sorted(need - pointed)))
if problems:
    print("LINK\tbad\t" + " · ".join(problems))
else:
    print("LINK\tok\t%d개" % len(pointed))

# 묶음 목록이 SKILL.md 와 어긋나면(진입 때 읽을 파일을 늘리거나 옛 글로 되돌리면) 위 글자 합이 통과해도 실제로 더 읽힌다.
row = next((line for line in text.split("\n") if line.startswith("| ① 계획 · DESIGN |")), "")
entry = set()
for seg in re.findall(r"들어갈 때(.*?)읽", row):
    entry |= set(re.findall(r"skills/sdd/references/([A-Za-z0-9_-]+\.md)", seg))
if entry == need:
    print("ENTRY\tok\t" + ", ".join(sorted(entry)))
else:
    print("ENTRY\tbad\t① DESIGN 줄 「들어갈 때 … 읽」의 참고 문서 %s ≠ 묶음 %s" % (sorted(entry) or "없음", sorted(need)))
PY
_es_err=$(head -c 200 "$_es_dir/err")
_es_size=$(grep '^SIZE' "$_es_dir/out" | cut -f2)
_es_size_d=$(grep '^SIZE' "$_es_dir/out" | cut -f3)
[ "$_es_size" = ok ] \
  && ok "sdd 첫 진입 묶음 글자 합 ≤ 13000" \
  || bad "sdd 첫 진입 묶음 글자 합 ≤ 13000" "${_es_size_d:-$_es_err}"
_es_link=$(grep '^LINK' "$_es_dir/out" | cut -f2)
_es_link_d=$(grep '^LINK' "$_es_dir/out" | cut -f3)
[ "$_es_link" = ok ] \
  && ok "sdd references 연결: 가리킨 파일이 다 있고 폴더의 .md가 다 가리켜졌다" \
  || bad "sdd references 연결: 가리킨 파일이 다 있고 폴더의 .md가 다 가리켜졌다" "${_es_link_d:-$_es_err}"
_es_entry=$(grep '^ENTRY' "$_es_dir/out" | cut -f2)
_es_entry_d=$(grep '^ENTRY' "$_es_dir/out" | cut -f3)
[ "$_es_entry" = ok ] \
  && ok "sdd 첫 진입 묶음의 참고 문서 = ① DESIGN 줄이 들어갈 때 읽으라는 파일" \
  || bad "sdd 첫 진입 묶음의 참고 문서 = ① DESIGN 줄이 들어갈 때 읽으라는 파일" "${_es_entry_d:-$_es_err}"

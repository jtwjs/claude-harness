# step 6: review-fixes

첫 새 세션 리뷰(72e0858b)의 지적을 고친다. 아래 글자 그대로 넣는다. 자리가 글자와 안 맞으면 고치지 말고 알린다.

- `tdd: false` (사유: ADR-072)

## 고칠 것

**1. `plugins/claude-harness/skills/harness-doctor/scripts/doctor.py`**

`ledgers`의 층 목록에서 디자인을 빼고, 반복이 끝난 뒤 새 함수를 부른다.

```python
    for layer, label, patterns in (("fe", "프론트", ("frontend.md", "frontend-*.md")), ("be", "백엔드", ("backend*.md",))):
```

```python
    rows += design_ledger(ctx, no, name, "fe" in layers)
    files = rule_files(ctx, "operations.md")
```

`ledgers` 바로 위에 함수를 더한다.

```python
def design_ledger(ctx, no, name, has_front):
    files = rule_files(ctx, "design.md")
    real = [f for f in files if re.search(r"^# 디자인 장부\s*$", read_text(f), re.M)]
    rows = [Row(WARN, no, name, "장부가 아닌 design.md: 이름 때문에 규칙 검사에서 빠짐", f.relative_to(ctx.root).as_posix(),
                "장부가 아니면 파일 이름을 바꾼다") for f in files if f not in real]
    declined = section(ctx, "rules").get("declined")
    version = read_json(PLUGIN / ".claude-plugin/plugin.json").get("version")
    if real:
        rows.append(Row(NOTE, no, name, f"디자인 장부의 「미정」 {sum(undecided(real))}개"))
    elif isinstance(declined, dict) and declined.get("design.md") == version:
        rows.append(Row(NOTE, no, name, "장부 없음(디자인): 이번 버전에서 만들지 않기로 함"))
    elif has_front:
        rows.append(Row(WARN, no, name, "장부 없음(디자인)", ".claude/rules", UPGRADE))
    return rows
```

**2. `plugins/claude-harness/skills/harness-doctor/SKILL.md`** 7-a 행: 「장부가 있는가, 「미정」이 몇 개인가」 바로 뒤에 더한다: ` (프론트 팩이 없는 화면 레포는 디자인 장부가 없어도 알리지 않는다)`

**3. `plugins/claude-harness/agents/code-reviewer.md`** 52줄: 이름 앞부분 괄호를 ``(`frontend*` · `backend*` · `design.md` · `operations*`)``로 바꾸고, 문장 `` 디자인 층은 `design.md` 하나다.``를 지운다. 그러면 「그 파일에서는」이 다시 같은 층의 파일 모두를 가리킨다.

**4. `plugins/claude-harness/templates/stacks/design/ledger/checkpoints.md`**: `| 레포에 AGENTS.md가 있으면 장부 경로 한 줄이 있다 | 장부 칸: 적는 법 |` 줄을 지운다. 프론트 · 백엔드 채점 기준에서는 0.146.0이 같은 줄을 뺐다.

**5. `plugins/claude-harness/templates/stacks/design/ledger/design.md`** 「적는 법」: 「(「해당 없음」은 그 일이 레포에 없을 때만)」을 `(「해당 없음」은 그 일이 레포에 없을 때와, 혼자 쓰는 도구라 접근성 · 말투 · 피할 말을 정하지 않을 때만)`으로 바꾼다.

## 수용 조건

- `git diff --name-only <기준 커밋>`이 위 다섯 파일뿐이다
- `bash scripts/syntax-check.sh` 종료 0
- `python3 plugins/claude-harness/scripts/rule_index.py --template check` 종료 0

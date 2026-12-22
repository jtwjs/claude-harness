# Step 11: review-fixes

## 읽어야 할 파일

- CLAUDE.md
- phases/wf-flow/step6.md 「D. 리뷰 절차」(고칠 줄이 들어간 자리)
- .claude/rules/non-obvious-patterns.md (이 레포의 함정 목록)

## 의도

- 리뷰 1회차 지적을 고친다: 글 리뷰 🟡 셋(review.md의 새 줄) · 코드 리뷰 🟡 하나(이름표와 업그레이드 끝 조건) · 코드 리뷰 제안 하나(재기 스크립트의 말)
- 채우는 수용 조건: AC-11(글 시험 줄이 글끼리 맞는다) · AC-2(옛 이름 0이 설치된 레포에서도 채워진다)

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072)
- 규칙 · 기준 글을 고치는 step이다. 아래 「새 글자」를 그대로 넣는다. 「지금」 글자가 파일에 정확히 1번 없으면 blocked로 멈춘다
- 이 step에서 쓰는 낱말의 뜻: 「규칙 글」은 review.md 「올리기 전 글 시험」 「경로 묶음」의 규칙 글 줄이 정한 파일이다(기준 브랜치의 `review.docPaths`, 없으면 `.claude/rules/**` · `CLAUDE.md`). 「막힘」 · 「빈칸」 · 「맞대기 행」은 step 6과 같다

**A. `plugins/claude-harness/skills/sdd/references/review.md` 「올리기 전 글 시험」** — 부르지 않는 조건을 references 글로 좁힌다(에이전트 글과 `SKILL.md`는 이름으로 불려 실린다)

```
지금:   - 그 절차 글을 경로로 가리키는 스킬 · 에이전트 글이 레포에 하나도 없으면 부르지 않는다. 그 글은 세션에 실리지 않아 시험해도 세션을 움직이지 못한다. 가리키는 줄을 먼저 고친다.
새 글자:   - 절차 글이 `**/skills/**/references/*.md`이면, 그 글을 경로로 가리키는 스킬 · 에이전트 글이 레포에 하나도 없을 때 부르지 않는다. 그 글은 세션에 실리지 않아 시험해도 세션을 움직이지 못한다. 가리키는 줄을 먼저 고친다. 에이전트 글과 `SKILL.md`는 이름으로 불려 실리므로 이 줄로 거르지 않는다.
```

**B. 같은 절** — 다시 부른 뒤의 판정을 한 갈래씩 적는다

```
지금:   - 다시 부를 때 통과 기준은 앞 회의 지적(빈칸 · 맞대기 행)이 다시 나오는지다. 다시 나오지 않으면 통과다. 새로 나온 막힘은 고치고 한 번 더 부른다. 새로 나온 빈칸 · 맞대기 행은 고치지 않고 PR 본문 「리뷰 결과」에 다음 후보로만 적는다.
새 글자:   - 다시 부를 때 통과 기준은 앞 회의 지적(막힘 · 빈칸 · 맞대기 행)이 다시 나오는지다. 하나라도 다시 나오면 위 줄대로 멈추고 보고한다. 다시 나오지 않고 새 막힘도 없으면 통과다. 새 막힘이 있으면 고치고 한 번만 더 부른다. 그 회에도 막힘이 남으면 더 부르지 않고 남은 행을 PR 본문 「리뷰 결과」에 적는다. 새로 나온 빈칸 · 맞대기 행은 고치지 않고 PR 본문 「리뷰 결과」에 다음 후보로만 적는다.
```

위 두 「지금」 · 「새 글자」의 줄 머리 들여쓰기(공백 둘 + `- `)는 파일의 것을 그대로 둔다

**C. 같은 파일 「같은 낱말을 거듭 짚는 때」 단락** — 「규칙 글」의 뜻을 한 곳에 맞춘다. 단락 안의 한 구절만 바꾼다

```
지금:   규칙 글(`.claude/harness.json` `review.docPaths`에 걸리는 파일)을 바꾼 PR에서
새 글자: 규칙 글(「올리기 전 글 시험」 「경로 묶음」의 규칙 글과 같다)을 바꾼 PR에서
```

**D. `plugins/claude-harness/skills/sdd/references/plan.md` §3 「규칙 글을 고치는 step」 줄** — 같은 뜻을 따로 적은 줄이라 같은 step에서 맞춘다. 줄 끝의 한 문장만 바꾼다

```
지금:   규칙 글은 `.claude/harness.json` `review.docPaths`에 걸리는 파일이다.
새 글자: 규칙 글은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「올리기 전 글 시험」 「경로 묶음」의 규칙 글과 같다.
```

**E. `plugins/claude-harness/skills/harness-init/SKILL.md` §0 끝 조건** — 이름표의 「지금」 칸에 든 새 경로가 옛 이름 검색에 걸리지 않게 한다. renames.tsv는 고치지 않는다(「지금」 칸의 글자는 설계서 「상세 설계」가 정했다)

```
지금:   - 끝나면 옛 이름 grep 0건과 `harness.version`을 확인한다.
새 글자: - 끝나면 옛 이름 grep 0건과 `harness.version`을 확인한다. 이름표 「지금」 칸에 든 새 경로(`sdd/references/<이름>.md`) 안의 글자는 옛 이름으로 세지 않는다.
```

**F. `evals/trigger/run_trigger.py` · `evals/trigger/README.md`** — 옵션이 하는 일을 실제대로 적는다(다른 플러그인은 그대로 실린다). 동작은 바꾸지 않는다. 글자만 바꾼다

```
지금(run_trigger.py 머리 설명):   - --plugin-dir 를 주면 설치본을 끄고 그 폴더의 플러그인만 싣는다. 실린 것이 그 폴더가 아니면 종료 2
새 글자: - --plugin-dir 를 주면 claude-harness 설치본을 끄고 그 폴더의 것을 싣는다(다른 플러그인은 그대로다). 실린 claude-harness 가 그 폴더가 아니면 종료 2

지금(run_trigger.py 옵션 도움말):   이 폴더의 플러그인만 싣고 잰다(설치본은 끈다). plugins/claude-harness 절대 경로
새 글자: claude-harness 설치본을 끄고 이 폴더의 것으로 잰다(다른 플러그인은 그대로다). plugins/claude-harness 절대 경로

지금(README.md):   설치본을 끄고 그 폴더만 싣는다.
새 글자: claude-harness 설치본을 끄고 그 폴더의 것을 싣는다(다른 플러그인은 그대로다).
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `verify`. 테스트는 없다, ADR-072)
- `grep -c '이름으로 불려 실리므로' plugins/claude-harness/skills/sdd/references/review.md` 1 · `grep -c '한 번만 더 부른다' plugins/claude-harness/skills/sdd/references/review.md` 1 · `grep -c 'review.docPaths.에 걸리는 파일' plugins/claude-harness/skills/sdd/references/review.md plugins/claude-harness/skills/sdd/references/plan.md` 둘 다 0
- `grep -c '안의 글자는 옛 이름으로 세지 않는다' plugins/claude-harness/skills/harness-init/SKILL.md` 1
- `grep -c '플러그인만 싣' evals/trigger/run_trigger.py` 0 · `grep -c '그 폴더만 싣는다' evals/trigger/README.md` 0
- `git diff --numstat <넘김 기준>..HEAD`가 다섯 파일 · 파일마다 더한 줄과 지운 줄이 같다(review.md 3 · 3, plan.md 1 · 1, harness-init 1 · 1, run_trigger.py 2 · 2, README.md 1 · 1)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 문법 검사만 돌려도 된다.
2. 결과는 검증 세션이 `phases/wf-flow/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- step 2~9의 금지사항과 같다. 스크립트는 `evals/trigger/run_trigger.py`의 글자 두 곳만 고친다(동작을 바꾸지 않는다).
- 위 여섯 곳 밖의 글자는 바꾸지 않는다.

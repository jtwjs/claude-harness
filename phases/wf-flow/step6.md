# Step 6: sdd-flow-text

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wf-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10 · AC-11
- docs/plans/wf-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-5 · 「코드 지도」의 `skills/sdd/SKILL.md` · `skills/sdd/references/plan.md` · `implement.md` · `ship.md` · `review.md` · `templates/.claude/references/track-brief.md` · `skills/conductor/references/doorbell.md` 줄
- docs/plans/wf-2026-12-22/ARCHITECTURE.md: 「상세 설계」의 계획 승인 칸 · 완료 보고 세 칸
- plugins/claude-harness/skills/pr-write/references/body-template.md: 「모델이 검증한 것」 · 「못 본 것」 · 「사람이 볼 것」 절 이름만(고치지 않는다)
- .claude/rules/non-obvious-patterns.md (이 레포의 함정 목록)

## 의도

- 채우는 수용 조건: AC-10(질문 세 묶음 · 보고 세 칸) · AC-11(리뷰 절차 세 줄 · 회고 규칙 셋) — 아래 새 글자를 줄째로 넣는다. 뜻을 다시 쓰지 않는다

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072)
- 규칙 · 기준 글을 고치는 step이다. 아래 「새 글자」를 그대로 넣는다. 고칠 자리를 못 찾으면 추측하지 말고 blocked로 멈춘다
- 이 step에서 쓰는 낱말의 뜻(판정할 수 있는 꼴):
  - 「규칙 글」: `.claude/harness.json` `review.docPaths`에 걸리는 파일
  - 「리뷰 회차」: `index.json` `reviews`에 한 줄로 남는 리뷰 한 번
  - 「빈칸」: `test-reader` 표의 「추측한 곳」 행. 「막힘」: 같은 표의 「막힘」 행. 「맞대기 행」: `design-reviewer` 맞대기 표의 행

**A. 계획 승인 칸** — `plugins/claude-harness/skills/sdd/references/plan.md`(step 2가 옮긴 계획 글) §5 「마무리」:
- 「5는 혼자일 때만,」 → 「4는 혼자일 때만,」
- 목록 4 · 5를 아래로 바꾼다(1 · 2 · 3 · 6 · 7은 그대로). 새 글자:

```
  4. 이해한 바 세 줄. 꼴은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md` 「② IMPLEMENT」 3번이다. 이 승인에서 같이 보고, 구현 전에 따로 멈추지 않는다. 나눔 모드는 구현 세션이 첫 넘김 뒤에 검증 세션에 보낸다
  5. 결정 세 묶음: 결정할 거리마다 추천을 붙여 세 묶음으로 가른다. 추천을 낼 수 없는 것은 그 묶음 안에 「추천 없음: <이유>」로 따로 적는다. 묶음이 비면 「없음」
     - ① 사람이 꼭 정할 것: 실행 · 배포 방식, 커밋 단위, 외부 요청 막기, 설계에 없던 기능 같은 갈림길. 추천과 함께 묻는다
     - ② 설계에 없던 제안: 에이전트가 더하자고 하는 것. 사람은 받을지만 고른다
     - ③ 스스로 정하고 알리는 기술 선택: 런타임 버전 · 저장소 · 스키마 · 테스트 도구 같은 것. 묻지 않고 정한 값을 한 줄씩 알린다. 이슈 댓글이 있으면 그 번호도 적는다
     - 세 묶음을 PR 본문 「결정 기록」에 옮긴다
```
- `plugins/claude-harness/skills/sdd/SKILL.md` 단계 표 ① 계획 · PLAN 행의 🙋 칸(59행 근처, step 2가 경로를 고친 뒤):
  - 지금: `스스로 정한 것 · 이해한 바 세 줄(혼자일 때)`
  - 새 글자: `이해한 바 세 줄(혼자일 때) · 결정 세 묶음(사람이 정할 것 · 설계에 없던 제안 · 스스로 정하고 알리는 기술 선택)`

**B. 계획 글의 회고 규칙 셋** — 같은 `plan.md` §3 「**금지사항 명시**」 줄 바로 뒤에 세 줄. 새 글자:

```
- **규칙 글을 고치는 step**: 규칙 줄에서 판정 대상을 가리키는 낱말(예: 「규칙 글」 · 「같은 지적」)은 step 「작업」에 지켰나 · 어겼나로 답이 나오는 꼴로 먼저 정의한다. 규칙 글은 `.claude/harness.json` `review.docPaths`에 걸리는 파일이다.
- **규칙 줄 고침은 새 글자로 넘긴다**: 구현 세션에 규칙 줄 고침을 넘길 때는 뜻이 아니라 새 글자를 줄째로 「작업」에 적는다. 바꿀 줄은 지금 글자와 새 글자를 나란히 둔다.
- **기준을 바꾸면 따로 적은 줄을 한 step에**: 「몇 곳째에 뺀다」 같은 기준을 바꾸면, 그 기준을 따로 적은 줄을 grep으로 먼저 다 찾아 같은 step에 넣는다.
```

**C. 완료 보고 세 칸** — 뜻의 정본은 `ship.md` 한 곳이다. 다른 곳은 가리키기만 한다.
- `plugins/claude-harness/skills/sdd/references/ship.md` 「⑤ 마무리(SHIP)」: 「**카탈로그**」 줄 바로 뒤에 한 줄. 새 글자:

```
- **마무리 보고 세 칸** — 마무리 보고(트랙이면 트랙 보고)와 구현 세션의 끝 메시지는 세 칸으로 끝낸다. 확인한 것: 실제로 돌린 것과 결과를 숫자로(예: 타입 검사 종료 코드 0 · 오류 0건). 못 본 것: 아직 확인하지 못한 범위. 사람이 직접 시험할 곳을 밝힌다. 다음 관문: 사람이나 검증 세션이 보고 나서야 넘어갈 단계(예: 머지는 사용자 확인 뒤). 말투가 아니라 주장 뒤의 증거를 보게 하려는 것이다. PR 본문에서는 세 칸이 각각 「모델이 검증한 것」 · 「못 본 것」 · 「사람이 볼 것」 절로 간다. 새 절을 만들지 않는다.
```
- `plugins/claude-harness/skills/sdd/references/implement.md` 「② IMPLEMENT」 4번:
  - 지금: `메시지의 「못 본 것」에는 돌려 보지 못한 것을 적는다. 테스트를 안 돌린 것은 늘 그러므로 적지 않는다.`
  - 새 글자: `메시지는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/ship.md` 「마무리 보고 세 칸」의 세 칸으로 쓴다. 「못 본 것」에 테스트를 안 돌린 것은 늘 그러므로 적지 않는다.`
- `plugins/claude-harness/skills/conductor/references/doorbell.md:27` 메시지 칸:
  - 지금: `step N 구현 끝 · 못 본 것: <한 줄 또는 없음>`
  - 새 글자: `step N 구현 끝 · 확인한 것: <한 줄> · 못 본 것: <한 줄 또는 없음> · 다음 관문: <한 줄>`
  - 「또는 `step N blocked — <이유 한 줄>`」은 그대로
- `plugins/claude-harness/skills/conductor/references/doorbell.md:23` 셋째 칸:
  - 지금: `세 줄 요약 · 판정 재료 7줄`
  - 새 글자: `세 줄 요약 · 완료 세 칸(확인한 것 · 못 본 것 · 다음 관문) · 판정 재료 7줄`
- `plugins/claude-harness/templates/.claude/references/track-brief.md` 「## 끝나면 지휘에 보고」:
  - 첫 문장 지금 `세 줄 요약 → 판정 재료 →` → 새 글자 `세 줄 요약 → 완료 세 칸 → 판정 재료 →`
  - 「**세 줄 요약**」 줄 바로 뒤에 한 줄. 새 글자:

```
- **완료 세 칸** — `sdd` ⑤의 마무리 보고 세 칸을 그대로 붙인다. 뜻과 꼴은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/ship.md` 「마무리 보고 세 칸」이 정본이다
```

**D. 리뷰 절차** — `plugins/claude-harness/skills/sdd/references/review.md`:
- 「## 올리기 전 글 시험」의 「- 절차 글이 바뀌었으면 `test-reader`를 부른다.」로 시작하는 줄 바로 앞에 세 줄. 새 글자:

```
- `test-reader`를 부르기 전에 절차 글마다 두 가지를 grep으로 찾는다.
  - 그 절차 글을 경로로 가리키는 스킬 · 에이전트 글이 레포에 하나도 없으면 부르지 않는다. 그 글은 세션에 실리지 않아 시험해도 세션을 움직이지 못한다. 가리키는 줄을 먼저 고친다.
  - 바꾼 줄이 정하려는 것을 이미 실리는 다른 글이 정하고 있으면 부르지 않는다. 같은 것을 두 곳에 두지 않게 바꾼 줄을 먼저 고친다.
```
- 같은 절 「- 지적이 나오면 글을 쓴 세션이 고치고 한 번 다시 부른다.」 줄의 하위 목록 끝(「같은 지적은 같은 단계의 같은 빈칸이다.」로 시작하는 줄 뒤)에 두 줄. 새 글자:

```
  - 다시 부를 때 통과 기준은 앞 회의 지적(빈칸 · 맞대기 행)이 다시 나오는지다. 다시 나오지 않으면 통과다. 새로 나온 막힘은 고치고 한 번 더 부른다. 새로 나온 빈칸 · 맞대기 행은 고치지 않고 PR 본문 「리뷰 결과」에 다음 후보로만 적는다.
  - 맞대기의 같은 지적은 같은 옛 줄(`OLD`의 줄)에서 같은 뜻 차이를 짚은 행이다. 옛 줄이 같아도 짚은 차이가 다르면 다른 지적이다.
```
- 「## 새 세션 리뷰」 6번 줄 뒤(「**다시 부르는 때**」 앞)에 한 단락. 새 글자:

```
**같은 낱말을 거듭 짚는 때** — 규칙 글(`.claude/harness.json` `review.docPaths`에 걸리는 파일)을 바꾼 PR에서, 같은 낱말을 짚은 지적이 리뷰 회차 셋 이상(`reviews`의 줄로 센다)에 나오면, 고치기 전에 그 낱말을 줄일지 지울지 사람에게 먼저 묻는다. 나눔 모드면 지휘를 거친다.
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `verify`. 테스트는 없다, ADR-072)
- `grep -c '결정 세 묶음' plugins/claude-harness/skills/sdd/references/plan.md plugins/claude-harness/skills/sdd/SKILL.md` 모두 1 이상 · `grep -c '스스로 정한 것 · 이해한 바' plugins/claude-harness/skills/sdd/SKILL.md` 0
- `grep -c '마무리 보고 세 칸' plugins/claude-harness/skills/sdd/references/ship.md plugins/claude-harness/skills/sdd/references/implement.md plugins/claude-harness/templates/.claude/references/track-brief.md` 모두 1 이상 · `grep -c '다음 관문' plugins/claude-harness/skills/conductor/references/doorbell.md` 2
- `grep -c '같은 옛 줄' plugins/claude-harness/skills/sdd/references/review.md` 1 · `grep -c '같은 낱말을 거듭' plugins/claude-harness/skills/sdd/references/review.md` 1 · `grep -c '규칙 줄 고침은 새 글자로' plugins/claude-harness/skills/sdd/references/plan.md` 1 · `grep -c '기본안' plugins/claude-harness/skills/sdd/references/plan.md` 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 문법 검사만 돌려도 된다.
2. 아키텍처 체크리스트 대조 — docs/plans/wf-2026-12-22/ARCHITECTURE.md 「불변 규칙」.
3. 결과는 검증 세션이 `phases/wf-flow/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/` · `docs/plans/wf-2026-12-22/` · `evals/results/` · `docs/absorb-log.md`의 옛 이름)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 훅 · 스크립트(`*.py` · `*.sh`) · 에이전트 글(`plugins/claude-harness/agents/*.md`) · 이 레포 자신의 `CLAUDE.md` · `.claude/rules/`는 고치지 않는다(R-1 · R-2). 예외는 step 8의 `evals/trigger/run_trigger.py` 하나다. 고쳐야 하면 blocked로 멈춘다.
- 커밋에 사람 이름 · 개인 컴퓨터 실제 경로를 쓰지 않는다. 지시문이 고른 두 낱말(step 4가 빼는 낱말과 그 짝)도 쓰지 않는다(R-5).

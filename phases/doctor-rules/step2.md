# Step 2: sdd-stage-and-review-text

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-16
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「코드 지도」의 PR 3 줄 가운데 P/skills/sdd/ 아래 파일 · P/agents/design-reviewer.md
- P/skills/sdd/SKILL.md 「단계의 시작과 끝」 · 「단계로 바로 들어가기」
- P/skills/sdd/references/review.md 「회차 기록」 · P/skills/sdd/references/review-criteria.md 「글 리뷰」 · P/agents/design-reviewer.md 「글 리뷰」

## 의도

- 채우는 수용 조건: AC-16. 리뷰만 · 설계만 시킨 사람이 처음부터 돌지 않게 하고, 단계가 끝났는지를 한 줄로 가른다
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

아래 글자를 그대로 쓴다. 적지 않은 문장은 그대로 둔다. 「지금」은 줄에서 바꿀 부분만 적었다.

### 1. `P/skills/sdd/SKILL.md` 「단계로 바로 들어가기」

- 첫 문장. 지금: 「(계획 · 시안 그리기 · 시안 평가 · 화면 대조)」 → 새: 「(설계 · 계획 · 리뷰 · 시안 그리기 · 시안 평가 · 화면 대조)」
- 표에서 「계획」 행 앞에 더한다

  ```markdown
  | 설계 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/interview.md`, 이어서 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design.md` | 없음. 받은 요청에서 시작한다 |
  ```

- 「계획」 행 뒤에 더한다

  ```markdown
  | 리뷰 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` | 커밋한 변경. 세 장은 있으면 읽는다 |
  ```

- 표 아래 목록의 첫 줄 앞에 둘을 더한다

  ```markdown
  - 설계만 시켰으면 위 「단계의 시작과 끝」의 설계 완료 기준에서 멈춘다. 계획으로 넘어가지 않는다
  - 리뷰만 시켰으면 지적을 보고하고 멈춘다. 고치는 것은 사용자가 시켰을 때만 한다. 세 장이 없어도 리뷰한다. 그때 체크리스트에서 세 장과 견주는 축은 「해당 없음: 설계 문서 없음」으로 적고, `phases/`가 없으면 회차 기록 대신 보고에 적는다
  ```

- 지금: 「- 앞 결과가 없으면 무엇이 없는지」 → 새: 「- 리뷰 말고는, 앞 결과가 없으면 무엇이 없는지」

### 2. 같은 파일 「단계의 시작과 끝」 목록 뒤

```markdown
단계마다 아래가 맞을 때만 `단계 끝:` 줄을 쓴다.

| 단계 | 완료 기준 |
|---|---|
| 설계 | 설계서 최종본이 승인됐고, 세 장을 쓴 뒤 구현 시작 관문(`gate.py`)이 종료 0이다 |
| 계획 | 계획이 승인됐고, step 파일의 미해결 `⚠️`가 0개다 |
| 구현 | 모든 step의 `status`가 `completed`다 |
| 리뷰 | `references/review.md`가 부르라고 한 리뷰가 다 끝났고, 고치지 않은 🔴 · 🟡 · 확인 필요마다 사람의 답이나 안 고친 이유가 적혀 있다 |
| 회고 | `references/reflect.md` 「④ REFLECT — 출구 조건」이 맞는다 |
| 마무리 | PR이 열렸고, 지운 설계 세트가 PR 본문에 적은 sha에서 읽히고, 마무리 보고를 냈다. 지울 세트가 없으면 가운데 것은 보지 않는다 |
```

### 3. `P/skills/sdd/references/review.md` 「회차 기록」

- 지금: 「보안 지적은 리뷰 기준 「정확성과 보안」의 보안 줄에 걸려 낸 지적이다.」 → 새: 「보안 지적은 리뷰 기준 「정확성과 보안」의 보안 줄에 걸리는 지적이다. 체크리스트 · 새 세션 리뷰 · 규칙 판정 가운데 어디서 나왔든 같다.」
- 지금: 「이 줄과 아래 넷을 건너뛴다」 → 새: 「이 줄과 아래 다섯을 건너뛴다」. 하위 목록이 넷에서 다섯으로 는다
- 하위 목록 끝(「가린 줄을 고치면 `fixed`만 …」 뒤)에 더한다

  ```markdown
    - 가린 지적을 고치는 step 파일과 커밋 메시지에는 `보안 지적 <번호>`와 고칠 파일만 쓴다. 무엇이 어떻게 뚫리는지는 쓰지 않는다. 고치는 세션은 그 내용을 위 원문 파일에서 읽는다
  ```

### 4. 글 리뷰 기준

- `P/skills/sdd/references/review-criteria.md` 「글 리뷰」. 지금: 「아래 다섯만 낸다.」 → 새: 「아래 목록에 있는 것만 낸다.」
- 같은 목록의 「작성 기준 어김」 뒤에 더한다

  ```markdown
  - **옛 결정과 충돌**: 새 글이 사용자가 이미 정한 것(`DECIDED` · `ADR` · 그 글이 가리키는 결정)과 다른 일을 시키는데, 그 결정을 바꾼다는 말이 없다. 결정이 옳은지는 따지지 않는다
  ```

- `P/agents/design-reviewer.md` 「글 리뷰」 4번. 지금: 「「글 리뷰」의 다섯을 찾는다.」 → 새: 「「글 리뷰」의 목록에 있는 것을 찾는다.」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- `python3 scripts/hook-scenes.py` 어긋남 0
- `git grep -nE '아래 다섯만|의 다섯을 찾는다' -- plugins/claude-harness` 0줄
- 「단계로 바로 들어가기」 표에 설계 · 리뷰 행이 있고, 완료 기준 표에 단계 여섯이 다 있다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 새 글이 가리키는 절 이름과 파일이 실제로 있는지 본다
2. 결과는 검증 세션이 `phases/doctor-rules/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · 틀의 규칙)과 `P/skills/sdd/references/reflect.md`를 고치지 않는다. 뒤의 것은 다른 트랙이 고치는 중이다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다

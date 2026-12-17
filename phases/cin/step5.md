# Step 5: fix-track-brief-cards

## 읽어야 할 파일

- CLAUDE.md, docs/cin-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-067 결정 4: `sdd` ⑤는 `sdd` 카드 다음 입구 카드를 카드마다 「보내기」, 결과 줄은 카드마다 하나)
- `plugins/claude-harness/templates/.claude/references/track-brief.md` 57행 · 71행(트랙이 지휘에 보고하는 틀)
- `plugins/claude-harness/docs/learning-level.md` 「입구 카드」 절(step 2 결과)

## 의도

- 채우는 수용 조건: AC-3 보강 — 리뷰 1회차 지적 9799ed9-1(🟡). 트랙 보고 틀이 카드 한 장 · 결과 한 줄을 전제로 적혀 있어, 입구 카드를 못 보낸 결과가 지휘 보고에서 빠진다. 지휘 승인(2026-12-17, 소유 경로 밖 한 줄)
- `tdd: false` 이유: 템플릿 글 한 줄이다. 레포 「필요한 테스트」 기준 밖

## 작업

- `plugins/claude-harness/templates/.claude/references/track-brief.md` 71행 「**학습 카드**」 항목만 고친다. 뜻:
  - `sdd` ⑤에서 낸 카드들(`sdd` 카드와, `learning-level.md` 「입구 카드」대로 낸 입구 카드)과 카드마다 보낸 결과 한 줄을 그대로 붙인다
  - ⑤를 거치지 않았으면 `sdd` 카드를 지금 쓰고, 「입구 카드」 절대로 낼 입구 카드가 있는지도 본 뒤, 카드마다 `learning-level.md` 「보내기」대로 보낸다
  - 「시행착오」 문장은 그대로 둔다
- 57행과 다른 줄은 고치지 않는다. 카드 꼴을 여기 다시 쓰지 않는다(정본은 `learning-level.md`)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다(템플릿은 `@docs` 묶음)
- 확인 명령: `grep -n '입구 카드' plugins/claude-harness/templates/.claude/references/track-brief.md` 한 줄 이상 · `git diff --numstat` 이 파일 1 1
- 엣지 5축: `tdd: false` step이라 두지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — 카드 꼴을 다시 쓰지 않고 정본을 가리킨다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/cin/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(`phases/*/` 지난 step · `docs/` 지난 설계)은 고치지 않는다(`phases/lcd/step2.md`에 옛 글자가 있어도 그대로).
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.

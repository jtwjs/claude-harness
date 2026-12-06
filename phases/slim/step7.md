# Step 7: review-1-fixes

## 읽어야 할 파일

- CLAUDE.md 「검증」, `.claude/rules/non-obvious-patterns.md`
- docs/slim-2026-12-06/PRD.md 「결정」 `sdd-user-first`
- plugins/claude-harness/skills/sdd/SKILL.md 13줄(사용자 지시 먼저 문단) · 52줄(③ REVIEW 줄)
- plugins/claude-harness/skills/sdd/SKILL.md 68줄 · references/design.md 126줄 · references/ship.md 13줄(사용자에게 내부 이름이 보이는 보고 형식 셋)
- plugins/claude-harness/docs/learning-level.md 3줄 · plugins/claude-harness/templates/.claude/references/track-brief.md 57줄 · plugins/claude-harness/skills/conductor/SKILL.md 45줄

## 의도

- 채우는 수용 조건: AC-8 · AC-3 — 리뷰 1회차(code-reviewer, 머리 345dcb7) 🟡 셋을 고친다
  - 345dcb7-1: 사용자 지시 먼저 문단의 「사용자에게 보이는 답에 내부 이름을 쓰지 않는다」가 같은 스킬의 보고 형식 셋(재개 현황의 상태 태그 · Readiness 표의 근거 위치 · 마무리 보고의 「쓴 원칙」 줄)과 부딪친다
  - 345dcb7-2: 소유 경로 밖 세 줄이 옮긴 ⑤ 마무리의 옛 자리(sdd SKILL.md)를 경로로 가리킨다. 트랙 예외(지휘 판정 2026-12-06): 세 줄의 경로만 바꾼다
  - 345dcb7-3: 크기 시험 고침은 검증 세션이 이 step 넘김 커밋에 넣었다(테스트 파일이라 구현 세션은 건드리지 않는다)
  - 🟢: ③ REVIEW 줄의 「그 파일 「위임」」이 review.md · sdd-review 중 어느 파일인지 흐려졌다
- tdd: false — 글 문장 · 경로 고침이라 「필요한 테스트」에 드는 동작이 없다

## 작업

- `plugins/claude-harness/skills/sdd/SKILL.md` 13줄: 「세션 사이 메시지와 레포 문서는 이 줄 밖이다.」를 「세션 사이 메시지 · 레포 문서 · 단계 표와 참고 문서가 정한 보고 형식(재개 현황 · Readiness 표 · 마무리 보고)은 이 줄 밖이다.」 꼴로 바꾼다. 문단의 다른 문장은 그대로
- 같은 파일 ③ REVIEW 줄: 「(부르는 조건은 그 파일 「위임」」 → 「(부르는 조건은 `sdd-review` 「위임」」. 🙋 칸(셋째 열)은 건드리지 않는다
- 세 줄의 가리킴 경로만 바꾼다. 다른 글자는 건드리지 않는다:
  - `plugins/claude-harness/docs/learning-level.md` 3줄: 「`skills/sdd/SKILL.md` ⑤ 마무리 「학습 카드」」 → 「`skills/sdd/references/ship.md` 「⑤ 마무리(SHIP)」의 「학습 카드」」
  - `plugins/claude-harness/templates/.claude/references/track-brief.md` 57줄: 「`${CLAUDE_PLUGIN_ROOT}/skills/sdd/SKILL.md` ⑤ 마무리가 정본이다」 → 「`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/ship.md` 「⑤ 마무리(SHIP)」가 정본이다」
  - `plugins/claude-harness/skills/conductor/SKILL.md` 45줄: 「같은 파일 ⑤ 마무리가 정본이다」 → 「`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/ship.md` 「⑤ 마무리(SHIP)」가 정본이다」. 같은 줄의 「재개」 가리킴(`skills/sdd/SKILL.md` 「재개」)은 그대로
- 첫 진입 묶음 상한은 ADR-046 참조(지금 12,015자)

## Acceptance Criteria

- `bash hooks/test.sh --since <넘김 sha>` 통과 — 검증 세션이 판정한다(크기 시험 셋째 줄 포함)
- `grep -rn 'sdd/SKILL.md` ⑤\|같은 파일 ⑤ 마무리' plugins/` 출력 0줄

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/slim/index.json`의 step 7에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 트랙 예외 세 줄 말고 소유 경로 밖 파일을 고치지 않는다. 그 세 줄도 경로 글자만 바꾼다
- `~/.claude` 아래를 읽지 않는다.

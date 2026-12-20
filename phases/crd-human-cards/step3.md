# Step 3: conductor-texts-version

## 읽어야 할 파일

- CLAUDE.md
- `.claude/rules/non-obvious-patterns.md`: 커밋 전에 더한 줄 확인 · 정본 글의 꼴을 바꾸면 보고 틀도 고친다
- docs/plans/crd-2026-12-20/PLAN.md: 2절 「의도」의 `conductor` 두 줄 · 「검증」 표의 `conductor/SKILL.md`와 `track-brief.md` 줄 · 「흐름 표와 버전」의 둘째 줄
- docs/plans/crd-2026-12-20/ADR.md: D2 · D5 · D6

## 의도

- 채우는 완료 조건: 세 곳의 글이 카드 파일을 가리킨다
- 이유: 지휘가 의도 카드를 올리고 검증 카드를 옮긴다. 정본의 꼴이 바뀌면 보고 틀도 같이 바뀌어야 한다

## 작업

경로 앞의 `plugins/claude-harness/`는 줄여 쓴다. PLAN.md 2절의 표대로 고친다.

- `skills/conductor/references/dispatch.md` §5 「여는 조건」 아래에 의도 카드 줄을 더한다. 작은 일과 이미 같이 설계한 일은 건너뛴다고 쓴다
- `skills/conductor/references/seat.md` 「세 자리 역할」 표의 지휘 행에 「의도 카드 쓰기」를 더한다. 열 수를 바꾸지 않는다
- `skills/conductor/SKILL.md` 「사용자에게 올리는 현황」: 머지 질문 줄의 꼴은 그대로 두고, 볼 것이 있으면 PR 본문의 검증 카드를 줄 아래에 그대로 붙인다고 더한다. 지휘가 고쳐 쓰지 않는다
- `templates/.claude/references/track-brief.md` 판정 재료 7: 검증 카드는 PR 본문에 있고 지휘가 거기서 옮긴다고 더한다
- 버전을 0.106.0으로: `.claude-plugin/plugin.json`(플러그인 폴더) · 레포 루트 `.claude-plugin/marketplace.json`의 플러그인 버전 줄(`0.105.1`인 줄만) · 레포 루트 `.claude/harness.json`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- (검증 세션) `grep -rln '볼 것과 여는 법' plugins/`에 `human-card.md`만 나온다
- (검증 세션) `grep -rn 'human-card.md' plugins/`에 의도 · 스펙 · 검증 쪽 글이 모두 나온다
- (검증 세션) `0.105.1`이 버전 파일에 남지 않았다

`tdd: false` 사유: 이 레포에는 테스트가 없다(ADR-072).

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`만 돌리고 커밋한다. 나머지 확인은 검증 세션이 한다
2. 결과는 검증 세션이 `index.json`에 적는다

## 금지사항

- `plugins/claude-harness/hooks/`와 모든 `.py` 파일은 고치지 않는다. 고쳐야 할 것 같으면 멈추고 이유를 보낸다
- 새 테스트 파일을 만들지 않는다(ADR-072)
- 아래 「작업」에 없는 글은 고치지 않는다. 옆 문장을 다듬지 않는다
- 카드의 칸 이름과 차례를 `human-card.md` 밖에 다시 적지 않는다
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 회사 식별자 · 질문 도구의 이름을 쓰지 않는다. 사용자는 「사용자」로, 질문 도구는 「질문 자리」로 쓴다
- hook 우회(`--no-verify`) 금지. `~/.claude` 아래를 읽지 않는다
- 쌓기만 하는 기록(`docs/` · 다른 `phases/`)은 고치지 않는다

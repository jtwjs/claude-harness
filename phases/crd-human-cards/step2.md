# Step 2: verify-card-texts

## 읽어야 할 파일

- CLAUDE.md
- `.claude/rules/non-obvious-patterns.md`: 커밋 전에 더한 줄 확인 · 정본 글의 꼴을 바꾸면 보고 틀도 고친다
- docs/plans/crd-2026-12-20/PLAN.md: 1절의 「검증」 · 2절 「검증」 표의 위 네 줄과 맨 아래 줄
- docs/plans/crd-2026-12-20/ADR.md: D1 · D4 · D6

## 의도

- 채우는 완료 조건: 볼 것마다 링크나 명령 하나와 통과 기준이 있다 · 새 검증 카드의 남은 항목 수가 볼 것 수와 같다
- 이유: 머지를 정하는 카드다. 머지 가드가 이 절을 센다

## 작업

경로 앞의 `plugins/claude-harness/`는 줄여 쓴다. PLAN.md 2절의 표대로 고친다.

- `skills/sdd-review/SKILL.md` §4의 5: 사람 몫인 수용 조건을 고르는 법(표의 열 · 옛 꼴의 `👤` · `없음`)은 그대로 둔다
- `skills/pr-write/SKILL.md` 5단계: 체크와 「건너뜀」을 트랙이 달지 않는다는 글은 그대로 둔다
- `skills/pr-write/references/body-template.md` 「사람이 볼 것」: 절 제목을 바꾸지 않는다. 안내 주석에서 이 카드를 가리키고, 옛 예 한 줄(`- [ ] AC-N — …`)은 지운다. 볼 것이 없으면 `없음` 한 줄이라는 글은 남긴다
- `skills/sdd/references/ship.md`: 세 줄 요약의 N은 검증 카드의 볼 것 줄 수다
- `templates/.github/PULL_REQUEST_TEMPLATE.md`: 이 파일은 다른 레포에 복사된다. 변수가 치환되지 않으니 「하네스 플러그인의 `skills/sdd/references/human-card.md`」라고 쓴다. 하네스를 안 쓰는 사람도 채울 수 있게 `- [ ]` · `[x]` · `건너뜀` · 「없음」 설명은 남긴다
- 옛 꼴이 남았는지 `grep -rn '기준 한 구절' plugins/`로 본다. 설계서 「테스트 계획」 표의 설명은 그대로 둔다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- (검증 세션) `human-card.md`의 예를 머지 가드의 `human_left`에 넣으면 2, 모두 체크하면 0이다
- (검증 세션) `git diff --numstat origin/main -- plugins/claude-harness/hooks/`가 빈 출력이다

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

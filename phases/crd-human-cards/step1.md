# Step 1: card-file-intent-spec

## 읽어야 할 파일

- CLAUDE.md
- `.claude/rules/non-obvious-patterns.md`: 커밋 전에 더한 줄 확인 · 정본 글의 꼴을 바꾸면 보고 틀도 고친다
- docs/plans/crd-2026-12-20/PLAN.md: 1절 전부 · 2절 「의도」의 `sdd` 두 줄 · 「스펙」 표 · 「흐름 표와 버전」의 첫 줄 · 4절
- docs/plans/crd-2026-12-20/ADR.md: D1 · D2 · D3 · D5 · D7 · D8

## 의도

- 채우는 완료 조건: 카드 꼴의 글이 한 파일에만 있다 · 새 틀의 설계서가 칸 순서 검사를 통과하고 카드가 없으면 걸린다
- 이유: 나머지 글이 모두 이 파일을 가리킨다

## 작업

경로 앞의 `plugins/claude-harness/skills/`는 줄여 쓴다.

- `sdd/references/human-card.md`를 새로 만든다. PLAN.md 1절의 네 백틱 울타리 안 글을 글자 그대로 옮긴다
- `sdd/references/interview.md` · `sdd/SKILL.md` · `sdd/references/design.md`를 PLAN.md 2절의 표대로 고친다. 다른 파일을 가리킬 때는 그 파일이 이미 쓰는 꼴(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/human-card.md`)로 쓴다
- `sdd/references/design.md` 틀 블록: 맨 위 `# <기능> 설계 문서` 다음이 `## 스펙 카드`, 그다음이 `### 전체 구조`, 그다음이 `## 가설`이다. 「←」 뒤 설명에는 카드의 칸 이름을 적지 않고 `human-card.md`를 가리킨다. 칸 순서 검사가 이 블록의 제목 줄을 읽는다
- `sdd/references/flow.md`: 「의도 카드」 · 「스펙 카드」 줄을 더하고 「사람이 볼 것」 줄을 고친다. 카탈로그 `design` 카드 줄은 그대로 둔다
- 「3. 전체 구조」를 번호까지 붙여 가리키는 글이 남았는지 `grep -rn '3\. 전체 구조' plugins/`로 본다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- (검증 세션) 새 틀 · 옛 틀 설계서 넷을 `design_doc_check.py`에 넣은 결과가 PLAN.md 4절의 표와 같다
- (검증 세션) `docs_copy.py`가 뽑은 일곱 칸이 카드가 있을 때와 없을 때 같다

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

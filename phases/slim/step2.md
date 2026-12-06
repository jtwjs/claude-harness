# Step 2: user-first

## 읽어야 할 파일

- CLAUDE.md 「검증」, `.claude/rules/non-obvious-patterns.md`
- docs/slim-2026-12-06/PRD.md 「결정」 `sdd-user-first` · `sdd-three-docs-path`
- docs/slim-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」의 「사용자 지시 먼저 문단」 · 「질문지 순서 줄」 · 「단계 표 칸」 ① DESIGN (이 step의 정본)
- plugins/claude-harness/skills/sdd/SKILL.md · references/interview.md (step 1 결과)
- plugins/claude-harness/docs/principles/ask-questions.md 5 · 10 · 24줄 (읽기만 — 고치지 않는다)
- plugins/claude-harness/docs/principles/write-for-agents.md (스킬 글을 쓸 때 원칙)

## 의도

- 채우는 수용 조건: AC-8 · AC-9 · AC-10 — 사용자가 파일 쓰기 · 명령 실행을 막아도 답에 절차 질문 · 「원래라면」 · 내부 이름이 붙지 않게 하고, 다른 사람만 아는 빈칸을 첫 답에서 바로 보낼 질문 문장으로 내게 한다
- tdd: false — 스킬 글 문장이라 「필요한 테스트」 (가)~(바)에 드는 동작이 없다. step 1의 크기 시험이 묶음 상한을 받친다

## 작업

- `SKILL.md`: 원칙 줄(「**원칙**: 판단 전에 …」) 바로 뒤에 사용자 지시 먼저 문단을 둔다. 뜻은 설계서 「사용자 지시 먼저 문단」 다섯 줄이고, 글은 이 파일의 다른 문단과 같은 꼴(한 문장에 사실 하나 · 조건 먼저)로 쓴다. 다섯 뜻이 다 들어간다
- `SKILL.md` 단계 표 ① PLAN · ④ REFLECT의 맡는 것 칸(가운데 열) 머리에도 「들어갈 때 <그 파일 경로>를 읽고」 꼴을 둔다. 지시문이 「단계 표에 「이 단계에 들어갈 때 읽는다」를 한 줄씩」이라 했는데 step 1 뒤 이 두 줄에 그 말이 없다. 가리키는 파일은 지금 칸 그대로(PLAN은 `sdd-plan` SKILL.md, ④는 reflect.md)이고, 🙋 칸은 건드리지 않는다
- `SKILL.md` 단계 표 ① DESIGN 🙋 칸: 「세 장 저장 경로」 → 「세 장 저장 경로(따로 묻지 않고 최종본 승인 화면에 추천 경로를 같이 보인다)」. 🙋 칸의 다른 항목 · 항목 수는 그대로
- `references/interview.md` 순서 1 끝에 질문지 순서 줄, 순서 3의 질문지 줄을 「첫 되비춤에서 쓴 질문지를 PRD 남은 `⚠️` 옆에 옮긴다」 꼴로(받는 사람 · 돌려받을 것 … 꼴은 그대로). 설계서 「질문지 순서 줄」대로
- 「애매하면 묻는다 · 멈춘다」 문장(SKILL.md 9 · 26줄, interview.md 크기 절)은 고치지 않는다. 사용자 지시 먼저 문단은 그 문장을 지우지 않고, 사용자가 쓰기 · 실행을 막은 요청에서 절차 질문을 뺄 때만 앞선다
- 첫 진입 묶음 상한(ADR-046)을 넘으면 문장을 줄이고, 그래도 넘으면 멈추고 이유를 검증 세션에 보낸다

## Acceptance Criteria

- `bash hooks/test.sh --since <넘김 sha>` 통과 — 검증 세션이 판정한다(step 1 크기 시험 포함)
- 검증 세션이 글로 확인: AC-8 다섯 뜻 · AC-9 질문지 순서 줄 · AC-10 세 장 저장 경로 칸 · 🙋 칸 항목 수와 「애매하면」 문장 수가 step 1 뒤와 같음

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/slim/index.json`의 step 2에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 원칙 파일(`docs/principles/*`) · 다른 스킬을 고치지 않는다. sdd의 사람 확인 지점 수 · 「애매하면 멈춤」을 바꾸지 않는다

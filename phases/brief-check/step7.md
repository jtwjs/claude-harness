# Step 7: design-doc-cells

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8 · AC-42
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「코드 지도」의 `docs_copy.py` · `design.md` · `interview.md` · `human-card.md` 줄
- docs/plans/pmt-handoff-2026-12-23/ADR.md: ADR-103 사람의 기준을 설계서 맨 앞에 먼저 받는다
- plugins/claude-harness/skills/sdd/references/design.md (통째로)
- plugins/claude-harness/skills/sdd/scripts/docs_copy.py (통째로)
- plugins/claude-harness/skills/sdd/references/interview.md (통째로)
- plugins/claude-harness/skills/sdd/references/human-card.md (통째로)
- docs/plans/pmt-handoff-2026-12-23/DESIGN-DOC.md: 맨 앞 「기준선」 · 「추정 모음」 두 칸만

## 의도

- 채우는 수용 조건: AC-8 · AC-42 — 설계서 틀에 기준선과 추정 모음 두 칸을 두고, 복사 스크립트가 새 칸에서 가정을 읽게 한다

## 작업

- `design.md`의 「설계서 틀」 블록 맨 앞(`# <기능> 설계 문서` 바로 아래, `## 스펙 카드` 위)에 두 줄을 더한다
  - `## 기준선                  ← 무엇이 맞는지는 사용자가 정한다. 에이전트는 그 뜻만 정돈해 적고 사용자가 동의한다(지휘가 있으면 지휘가, 없으면 설계하는 세션이 적는다). 사용자가 말하지 않은 것은 채우지 않고 아래 「추정 모음」에 질문으로 남긴다. 지금 있는 코드나 글을 기준의 근거로 쓰지 않는다. 사용자가 친 글을 그대로 옮기지 않는다. 「이것이 할 일(<누가> 쓰고 사용자가 동의, 날짜): …」 한 줄(그 아래에 왜 그것이 맞는지를 더 적을 수 있다)과 「이 입력이면 이 결과, 아니면 실패」. 모르면 「없음: <이유>」`
  - `## 추정 모음               ← 세 묶음: 사용자만 아는 뜻(열린 줄이 0이 되기 전에는 승인을 묻지 않는다) · 확인하면 아는 사실(승인 전에 닫는다) · 만들어 봐야 아는 것(볼 신호 · 날짜). 줄마다 `- [ ]` · `- [x]``
- `design.md` 「화면」의 칸 순서 검사 줄(「스펙 카드가 없던 틀로 시작한 …」 예외가 적힌 줄)에 같은 꼴의 예외를 더한다: 기준선 · 추정 모음 칸이 없던 틀로 시작한 설계서는 두 칸을 새로 더하지 않고 그대로 간다. 같은 줄에, 칸 순서 검사 뒤에 `python3 $(claude-harness root)/skills/sdd/scripts/baseline_check.py <설계서> [--brief <지시문 파일>]`을 돌리고 실패면 열지 않는다고 적는다
- `design.md`에 닫힌 줄과 열린 줄을 가르는 법을 한 줄 적는다: 되돌릴 수 있어 지휘가 정해 알린 것은 닫힌 줄이고, 사용자의 뜻을 짐작한 채 아직 안 물은 것은 열린 줄이다
- `design.md` 틀의 「우리 칸」 설명에서 「가정」을 빼고 「가정은 「추정 모음」에 쓴다」로 바꾼다. 「설계서와 세 장」 표의 `우리 칸의 제약 · 가정 · 비기능 수치` 줄도 가정의 출처를 「추정 모음」으로 맞춘다
- `design_doc_check.py`는 고치지 않는다. 틀에 더한 두 칸은 옛 설계서에서 「빠진 칸」으로 나오므로, 위 예외 줄이 「두 칸만 빠진 것은 옛 틀이라 넘어간다」를 말해야 한다
- `docs_copy.py`: PRD 「가정」 칸의 출처를 바꾼다. 설계서에 `## 추정 모음`이 있으면 「확인하면 아는 사실」 묶음의 `- [ ]` 줄과 「만들어 봐야 아는 것」 묶음의 줄을 그대로 복사한다. 없으면 지금처럼 「우리 칸」의 `- 가정:` 항목을 복사한다(AC-42). 「추정 모음」이 있을 때는 「우리 칸」에 `- 가정:` 항목이 없어도 거절하지 않는다. 복사 표시의 이름(`우리 칸의 가정`)은 바꾸지 않는다. 바꾸면 이미 쓴 PRD가 관문에서 걸린다
- `interview.md`: 맨 앞 차례에 한 줄을 더한다. 지휘가 없으면 설계를 시작할 때 이 세션이 사용자가 말한 뜻만 「이것이 할 일」 한 줄로 정돈해 적고, 사용자의 동의를 먼저 받는다. 사용자가 말하지 않은 것은 채우지 않고 질문으로 남긴다. 지금 있는 코드나 글을 기준의 근거로 쓰지 않는다. 사용자가 친 글을 그대로 옮기지 않는다. 기준이 비어도 자료 조사까지는 하고, 결정부터는 기다린다
- `human-card.md`: 스펙 카드의 「볼 것과 여는 법」 설명에 한 줄을 더한다. 첫 줄은 설계서 맨 위 「기준선」과 「추정 모음」의 닫힌 줄을 가리킨다
- step 5 판정에서 나온 한 줄: `plugins/claude-harness/templates/.claude/references/tracks.md`의 「최소한:」 목록에서 「돌릴 phase 경로」 항목을 지우고 번호를 다시 매긴다. 지시문 틀에 그 칸이 없어졌다
- step 6 판정에서 나온 두 줄
  - 지시문 틀(`plugins/claude-harness/templates/.claude/references/track-brief.md`)의 「의도」 줄 값에서 「이 칸 안에 `기준:`으로 시작하는 줄을 하나 둔다」를 「이 칸의 맨 끝에 `기준:`으로 시작하는 줄을 하나 둔다」로 바꾼다. 기준선 검사가 `기준:` 뒤부터 칸 끝까지를 설계서의 할 일 한 줄과 견준다
  - `plugins/claude-harness/skills/sdd/references/plan.md`에서 시작 관문 첫 줄의 큰 까닭을 적은 괄호에 「기준선」을 더하고, 그 줄 끝에 한 문장을 더한다: 「기준선」이면 설계서의 기준선 · 추정 모음을 닫은 뒤 다시 돌린다. 이 파일의 다른 줄은 고치지 않는다
- step 7 판정에서 나온 두 줄(따로 커밋 하나)
  - `design.md` 「설계서 순서」의 1번(초안) 앞에 한 줄을 더한다: 기준선과 추정 모음을 맨 먼저 연다. 기준선은 틀의 설명대로 적고 동의를 받는다. 같은 절의 그림에 칸 목록이 있으면 두 칸을 맨 앞에 더한다
  - `plan.md` 「관문에 나온 글」 표에 「기준선」 줄을 더한다: 할 일은 설계서의 기준선 · 추정 모음을 닫은 뒤 다시 돌린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0. 이 레포는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072). `verify.test`는 돌리지 않는다
- `python3 plugins/claude-harness/scripts/brief_check.py --count` 가 14(틀을 고친 뒤에도)
- `python3 plugins/claude-harness/skills/sdd/scripts/design_doc_check.py docs/plans/pmt-handoff-2026-12-23/DESIGN-DOC.md` 종료 0
- `python3 plugins/claude-harness/skills/sdd/scripts/docs_copy.py docs/plans/pmt-handoff-2026-12-23` 뒤 `git diff --stat -- docs/plans/pmt-handoff-2026-12-23/PRD.md`: 「가정」 칸만 바뀐다. 바뀐 PRD는 검증 세션이 지문을 다시 적고 커밋한다
- 검증 세션이 임시 폴더의 옛 꼴 설계서로 AC-42를 돌린다

## 검증 절차

1. 검증 세션이 위 명령과 「의도」의 수용 조건을 임시 폴더에서 돌린다. 구현 세션은 문법 검사만 돌려도 된다
2. `docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md`의 「경계 · 의존 방향」과 적힌 불변 규칙에 대조한다
3. 결과는 검증 세션이 `phases/brief-check/index.json`의 이 step에 적는다(`completed` + `summary` · `error` + `error_message` · `blocked` + `blocked_reason`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 새 테스트 파일 만들기 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- `.claude/rules/` · `CLAUDE.md` · `plugins/claude-harness/templates/.claude/rules/`는 고치지 않는다
- 이 레포는 공개다. 사람 이름 · 홈 경로 · 지시문의 글을 코드 · 글 · 커밋에 쓰지 않는다
- 이 step만의 멈춤 조건: `docs_copy.py`의 견주기(`compare`)가 「가정」 칸의 새 출처 때문에 이 작업의 PRD를 「글이 다름」으로 내면, PRD를 손으로 고치지 말고 검증 세션에 알린다

# Step 1: terms-sheet

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-19
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「코드 지도」의 「셋째 PR」 표 · 「낱말 한 장과 작성 기준」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: 「플러그인 낱말은 한 장에 모으고 작성 기준을 한 곳에 둔다」의 결정과 그 아래 「풀이를 세는 꼴」 줄
- plugins/claude-harness/docs/principles/write-for-agents.md (낱말 장도 에이전트가 읽는 글이다)
- plugins/claude-harness/templates/.claude/references/track-brief.md · plugins/claude-harness/docs/track-common.md · plugins/claude-harness/skills/conductor/SKILL.md (후보 낱말이 나오는 글)

## 의도

- 채우는 수용 조건: AC-19의 앞 절반(낱말 한 장이 있다). 플러그인 낱말의 뜻을 한 곳에만 두려는 것이다. 풀이가 글마다 있으면 서로 달라진다
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

- 새 파일 `plugins/claude-harness/docs/terms.md` 하나를 만든다. 다른 파일은 고치지 않는다
- 꼴: 제목 한 줄 · 머리말 두세 줄(이 장이 무엇이고, 다른 글은 낱말의 이름만 쓴다는 것, 뜻을 고칠 때는 이 장의 그 줄을 고친다는 것) · 표 하나. 표의 칸은 `| 낱말 | 뜻 |` 둘뿐이다. 낱말 하나에 줄 하나다. 표 밖에 낱말의 뜻을 쓰지 않는다. 기계가 줄마다 낱말과 뜻을 읽을 수 있어야 한다
- 후보 낱말(이 목록에서만 고른다): 지휘 · 트랙 · 창구 세션 · 나눔 모드 · 하나 모드 · 검증 세션 · 구현 세션 · 지시문 · 공통 글 · 설계서 · 세 장 · 설계 세트 · phase · step · 판정 스크립트 · 실제 환경 step · 트랙 worktree · phase worktree · 장부 · 허브 · 저장소 세션 · 초인종 · PR 보고 · 끝 보고 · 완료 세 칸 · 판정 재료 · 실은 사실 · 올릴 것 · 카탈로그 · 세 줄 요약 · 사람이 볼 것 · 소유 경로 · 멈출 조건
- 올리는 기준: 그 낱말이 지시문 틀(`plugins/claude-harness/templates/.claude/references/track-brief.md`) · 공통 글(`plugins/claude-harness/docs/track-common.md`) · 지휘 스킬 글(`plugins/claude-harness/skills/conductor/` 아래) 가운데 한 곳 이상에 나오고, 뜻을 지금 플러그인의 코드나 글 한 줄로 확인할 수 있을 때만 올린다. 확인한 근거(파일과 줄)는 낱말 장에 쓰지 않고 구현 보고에 낱말마다 한 줄로 적는다
- 초안: 예전에 이 레포에 있던 용어집을 `git show 4577d98e^:docs/glossary.md`로 꺼내 본다. 그 줄을 그대로 옮기지 않는다. 줄마다 지금 코드와 글에서 뜻이 맞는지 확인하고, 맞는 것만 지금 말로 다시 쓴다. 옛 용어집의 ADR 번호 · 「처음 쓴 기능」 칸 · 설계 폴더 경로(`docs/{feature-YYYY-MM-DD}/`)는 옮기지 않는다
- 뜻 한 칸은 한두 문장이다. 그 낱말이 무엇인지와, 헷갈리기 쉬운 옆 낱말과 무엇이 다른지만 쓴다. 절차(언제 무엇을 한다)는 쓰지 않고 그 절차가 있는 글을 가리키지도 않는다
- 구현 보고의 낱말마다 한 줄에는 근거와 함께 셋 중 하나를 붙인다: 「같은 뜻으로 적혀 있음」(글에 그 뜻이 적혀 있다) · 「하나로 골랐음」(글마다 말이 조금 달라 하나로 골랐다. 고르지 않은 말의 파일과 줄도 적는다) · 「쓰임에서 끌어냄(추정)」(뜻을 적은 곳이 없어 쓰이는 모습에서 끌어냈다). 뒤의 둘은 사용자가 본다
- 후보 가운데 서로 같은 것을 가리키는 이름으로 보이는 쌍이 있으면 구현 보고에 「같은 것을 가리킴: <낱말> · <낱말> — <근거>」로 적는다. 합치지 않고 둘 다 올린다
- 올리지 않은 후보는 구현 보고에 「안 올림: <낱말> — <까닭>」으로 적는다
- 멈춤: 한 낱말의 뜻이 글마다 서로 다르면(예: 두 글이 같은 낱말로 다른 것을 가리킨다) 고르지 않는다. 그 낱말을 올리지 않고, 두 줄(파일과 줄)을 검증 세션에 보고한다. 어느 뜻이 맞는지는 사용자가 정한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `test -f plugins/claude-harness/docs/terms.md` 종료 0
- `grep -c '^| ' plugins/claude-harness/docs/terms.md` 가 올린 낱말 수 + 2(머리 줄 · 구분 줄)다
- `git diff --name-only origin/main...HEAD -- plugins` 에 이 step이 더한 것은 `plugins/claude-harness/docs/terms.md` 하나다
- 구현 보고에 올린 낱말마다 근거 한 줄, 안 올린 후보마다 까닭 한 줄이 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 이 레포에는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072).
2. 결과는 검증 세션이 `phases/terms-sheet/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리나 세컨드브레인의 내용을 쓰지 않는다.

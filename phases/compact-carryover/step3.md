# Step 3: design-procedure-lines

`tdd: false` — 글만 고친다. 이 레포에는 테스트가 없다(ADR-072(훅 · 규칙 재설계 전까지 테스트를 두지 않는다)).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-carryover-2026-12-23/PRD.md: 「무엇을」 · 「결정」의 「새 구조는 되풀이될 수를 사람에게 묻는다」 · 「잴 수 있는 구조 변경은 실패하는 검사를 먼저 둔다」 · 「수용 조건」의 AC-6, AC-7
- docs/plans/pmt-carryover-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-6 · 「상세 설계」의 「인터뷰 절차 글」 · 「계획 절차 글」
- plugins/claude-harness/skills/sdd/references/interview.md (통째로)
- plugins/claude-harness/skills/sdd/references/plan.md (통째로)
- plugins/claude-harness/docs/principles/write-for-agents.md (통째로. 절차 글을 쓰는 기준)

## 의도

- 채우는 수용 조건: AC-6, AC-7 — 설계 질문에 되풀이 질문을 더하고, 실패하는 검사를 먼저 두는 범위를 넓힌다

## 작업

두 줄만 고친다. 다른 줄은 건드리지 않는다.

1. `plugins/claude-harness/skills/sdd/references/interview.md`의 구조 점검 「아키텍처」 항목

   - 지금 글자(그 줄의 끝): `· 호출하는 쪽과 테스트가 같은 인터페이스를 지나간다`
   - 새 글자: 그 줄 끝에 마침표 없이 이어 아래를 글자 그대로 더한다(R-6). 앞 문장과는 마침표 하나와 빈칸 하나로 잇는다

     `새 구조를 둘 때는 같은 모양이 앞으로 몇 개 더 생기는지 묻는다. 수는 사람만 답한다. 답이 둘 이상이면, 그만큼 되풀이될 때 늘어나는 것이 짐인지 덤인지 한 줄로 적고 그에 맞춰 짓는다. 답이 없거나 하나면 지금 쓰는 것만 짓는다`

2. `plugins/claude-harness/skills/sdd/references/plan.md`의 이동 리팩터 줄

   - 지금 글자(줄 머리): `- **이동 리팩터(패키지 · 폴더 옮기기)는 세 step으로**: ① 측정 step(`kind: "measure"`) — 새 구조 규칙(ArchUnit · lint)을 임시로 돌려 RED를 확인하고 위반 목록을 summary에 남긴다 ② 이동 step(`tdd: false`, 사유 「테스트 파일도 rename · package 줄이 바뀐다」.`
   - 새 글자(줄 머리): `- **구조 규칙을 기계가 잴 수 있는 구조 변경(패키지 · 폴더 옮기기 · 모듈 가르기 · 의존 방향 바꾸기)은 세 step으로**: 못 재는 변경과 구조 규칙을 잴 도구가 없는 레포는 지금 그대로다. ① 측정 step(`kind: "measure"`) — 새 구조 규칙(ArchUnit · lint)을 임시로 돌려 RED를 확인하고 위반 목록을 summary에 남긴다 ② 변경 step(옮기기면 `tdd: false`, 사유 「테스트 파일도 rename · package 줄이 바뀐다」.`
   - 그 줄의 나머지(「바뀌는 기존 테스트 파일은 …」부터 줄 끝까지)는 글자 그대로 둔다

- 고친 뒤 옛 낱말을 찾는다: `grep -rn '이동 리팩터\|이동 step' plugins/ docs/hook-authoring.md CLAUDE.md`. 이 줄을 이름으로 가리키는 다른 글이 나오면 그 줄과 파일을 보고에 적는다. 그 글은 고치지 않는다(범위 밖). 검증 세션이 판정한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`.claude/harness.json`의 `verify.test`)
- AC-6: `grep -c '같은 모양이 앞으로 몇 개 더 생기는지' plugins/claude-harness/skills/sdd/references/interview.md`가 1이다. 더한 글이 위 새 글자와 글자가 같다(`grep -cF`로 문장 넷을 하나씩 찾아 모두 1)
- AC-7: `grep -n '모듈 가르기' plugins/claude-harness/skills/sdd/references/plan.md`와 `grep -n '의존 방향 바꾸기' …`가 같은 한 줄을 내고, 그 줄에 「못 재는 변경」과 「①과 ③을 빼고 ②만 둔다」가 있다(판정 뒤 지휘가 글을 바꿨다. 줄 머리의 새 글자도 그때 바뀌었다: 설계 세트의 「계획 절차 글」이 정본이다)
- `git diff --numstat origin/main -- plugins/claude-harness/skills/sdd/references/`가 두 파일에 더한 줄 1 · 뺀 줄 1씩이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/pmt-carryover-2026-12-23/ARCHITECTURE.md`의 경계 규칙, `.claude/rules/`의 판정.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/compact-carryover/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.

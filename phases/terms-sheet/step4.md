# Step 4: claude-md-line

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-19
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「코드 지도」의 「셋째 PR」 표 · 「낱말 한 장과 작성 기준」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: 「플러그인 낱말은 한 장에 모으고 작성 기준을 한 곳에 둔다」의 결정과 그 아래 「풀이를 세는 꼴」 줄

## 의도

- 채우는 것: 설계서 「10. 상세 설계」 셋째의 마지막 줄. 이 레포 CLAUDE.md는 용어집을 두지 않는다고 적어서, 낱말 장을 만들면 그 줄과 어긋난다. 사용자가 새 글자를 허락했다(2026-12-23)
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

- 하네스 레포 맨 위 `CLAUDE.md`의 한 줄만 바꾼다. 규칙 파일이라 사용자가 허락한 글자 그대로만 넣는다. 다른 줄은 건드리지 않는다
- 지금 글자: `- 시스템 문서와 용어집은 두지 않는다`
- 새 글자: ``- 시스템 문서와 프로젝트 용어집은 두지 않는다. 플러그인 낱말의 뜻은 `plugins/claude-harness/docs/terms.md` 한 장에만 둔다``
- 이 줄만 담은 커밋 하나로 올린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --numstat origin/main...HEAD -- CLAUDE.md` 가 `1	1	CLAUDE.md` 다
- `grep -c '시스템 문서와 프로젝트 용어집은 두지 않는다. 플러그인 낱말의 뜻은 \`plugins/claude-harness/docs/terms.md\` 한 장에만 둔다' CLAUDE.md` 가 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 이 레포에는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072).
2. 결과는 검증 세션이 `phases/terms-sheet/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리나 세컨드브레인의 내용을 쓰지 않는다.

# Step 7: version-bump

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (하네스 레포의 훅 작성 기준. 통째로. 훅을 고치기 전에 읽는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-7 · R-8 · 「코드 지도」의 「셋째 PR」 표 · 「통째 읽기 훅」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: 「프롬프트 글은 기본으로 통째로 읽게 한다」
- .claude/rules/non-obvious-patterns.md 의 「명령이 하는 일로 막는 훅은」 · 「막거나 세는 규칙에 예외를 더하면」 · 「경로를 판정하는 가드에서」 줄

## 의도

- 릴리스 준비. 검증 세션이 한다(지시문 틀이 나눔 모드의 버전 올리기를 검증 세션 몫으로 적는다)
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

- 세 파일의 버전 글자를 `0.123.0`에서 `0.124.0`으로 바꾼다: `.claude-plugin/marketplace.json` · `.claude/harness.json` · `plugins/claude-harness/.claude-plugin/plugin.json`. 커밋 하나다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 세 파일에 `"version": "0.124.0"`이 1줄씩이고 `0.123.0`은 0줄이다

## 검증 절차

1. 검증 세션이 위 AC의 장면을 임시 폴더에서 다시 돌린다. 이 레포에는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072).
2. 결과는 검증 세션이 `phases/whole-read/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 훅 기록)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 훅을 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG=<임시 파일>`을 주어 기록이 임시 파일로 가게 한다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리나 세컨드브레인의 내용을 코드 · 주석 · 커밋에 쓰지 않는다.
- 새 테스트 파일을 만들지 않는다(하네스 레포 ADR-072). 장면은 임시 폴더에서 손으로 돌리고 출력을 끝 메시지에 싣는다.
- 훅은 명령을 실행하지 않는다. 입력의 글자와 파일의 있음 · 크기만 본다.

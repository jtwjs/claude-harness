# Step 1: measure-before

`kind: "measure"`, `tdd: false`(사유: 측정만 한다. 이 레포는 테스트를 두지 않는다, ADR-072). 검증 세션이 돈다. 바꿀 파일이 없다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/hkf-guard-fixes-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2
- scripts/hook-scenes.py: `bdb` · `run_scene`(장면을 격리된 임시 홈에서 돌리는 법)

## 의도

- 채우는 수용 조건: AC-1 · AC-2의 「고치기 전」 값. 고친 뒤와 견줄 숫자를 남긴다

## 작업

- 고치기 전 위험 명령 훅(`plugins/claude-harness/hooks/block-dangerous-bash.sh`, 이 브랜치의 지금 커밋)에 AC-1의 네 명령과 AC-2의 두 명령을 하나씩 넣어 종료 코드와 훅 기록의 결과 칸을 잰다
- 명령 글은 레포 밖 임시 파일 안에서 낱말을 나눠 만든다. 레포에 적지 않는다
- `summary`에 실행한 명령(백틱)과 「여섯 개 가운데 종료 2가 몇 개」를 적는다

## Acceptance Criteria

- 여섯 명령의 종료 코드가 `summary`에 있다
- `bash scripts/syntax-check.sh` 통과(바꾼 파일이 없어도 한 번 돌린다)

## 검증 절차

1. 검증 세션이 장면 검사의 실행 함수로 여섯 명령을 돌린다.
2. 결과를 `phases/hkf-guard-fixes/index.json`의 이 step `summary`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.

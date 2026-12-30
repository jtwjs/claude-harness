# Step 7: measure-real-environment

`tdd: false` · `kind: "measure"`(사유: 코드를 바꾸지 않고 재기만 한다). 검증 세션이 돈다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-35 · AC-37 · AC-40 · AC-45 · AC-54
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「공통 관심사」의 비용 · 「테스트 전략」
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-138의 「막기 전 훅의 시간」

## 의도

- 채우는 수용 조건: AC-35, 그리고 진짜 세션 입력으로 본 AC-37 · AC-40 · AC-45

## 작업

- 시간: 첫 PR 앞(39a5c606) · 이 PR 앞(6b2f99cd) · 이 PR의 세 판에 네 입력을 같은 때에 번갈아 200번씩 넣어 가운데값을 견준다. 트랙 파일이 있는 폴더에서 잰다. 성공 뒤 훅의 두 길도 다시 잰다
- 실제 환경: 이 브랜치의 플러그인 폴더에서 `session_open.py render`가 낸 줄을, 이 컴퓨터의 설정과 끝이 같은 지어낸 틀로 임시 워크트리에서 부른다. 이어 훅에 실제 입력 꼴(가린 샘플)을 흘려 `track`을 보고, 단계 명령을 불러 작업 기록의 줄을 본다. 기록은 `CLAUDE_HARNESS_HOOK_LOG`로 임시 폴더에 쓴다
- 실제 자료: 이 컴퓨터의 비공개 낱말 목록으로 가림이 도는지는 걸린 여부만 본다. 목록의 낱말은 출력하지 않는다
- 유료로 세션을 돌리지 않는다. 진짜 세션이 줄을 남기는 것은 릴리스 뒤에 보므로 `summary`에 「못 봄」으로 적는다
- 돌린 명령과 잰 값을 `summary`에 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 네 입력 모두 가운데값이 첫 PR 앞보다 길지 않다(AC-35)
- 성공 뒤 훅의 가운데값이 30ms와 100ms를 넘지 않는다(AC-54)
- 실제 환경의 줄에 트랙 이름 · 할 일 · 이유가 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/work-track/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록 · 비공개 낱말 목록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 기록을 못 쓰거나 못 읽거나 틀려도 훅 · 스크립트 · 게이트의 판정과 종료 코드를 바꾸지 않는다(R-1 · R-11). 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-2). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.

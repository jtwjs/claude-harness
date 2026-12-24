# Step 7: real-env-run

## 읽어야 할 파일

- docs/plans/reload-2026-12-24/PRD.md: 「수용 조건」 · 「비기능」
- docs/plans/reload-2026-12-24/ARCHITECTURE.md: 「테스트 전략」

## 의도

- 채우는 수용 조건: AC-1 · AC-3 · AC-14 · AC-17을 실제 환경에서 한 번 더 본다 — 장면이 다 통과해도 실제 입력에서 깨지는 것을 리뷰 전에 찾는다
- tdd: false — 실제 환경 step이다(`kind: "measure"`). 검증 세션이 한다

## 작업

- 훅: 레포의 `plugins/claude-harness/hooks/stage-reread.sh`에 이 검증 세션의 실제 대화 기록 경로와 가린 입력(수정 호출 · 커밋 호출)을 흘려 종료 코드와 출력을 본다. 지금 깔린 설치본과 설정은 고치지 않는다
- 압축 뒤 안내: 같은 기록으로 `rule_log.py after-compact`를 돌려 경로 줄과 글자 수를 본다
- 현황: 임시 레포에 phase 워크트리를 만들고 무시 파일이 있을 때와 없을 때의 `tracks_status.py --no-gh` 출력을 본다
- 걸린 시간: 이 세션의 실제 기록으로 훅 한 번의 시간을 잰다
- 실행한 명령과 출력 끝부분을 `summary`에 남긴다

## Acceptance Criteria

- 위 넷의 출력이 PRD 「수용 조건」의 Then과 같다
- 훅 한 번이 0.3초 안에 끝난다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/reload-2026-12-24/ARCHITECTURE.md`의 「경계·의존 방향」과 「불변 규칙」.
3. 결과는 검증 세션이 `phases/reload/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지. 이 레포에서 테스트 파일에 해당하는 것은 `scripts/hook-scenes.py`다. 구현 세션은 이 파일을 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 커밋하기 전에 더한 줄에 사람 이름 · 개인 컴퓨터의 실제 경로가 없는지 본다. 이 레포는 공개돼 있다.

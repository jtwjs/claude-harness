# Step 6: replay-past-transcripts

## 읽어야 할 파일

- docs/plans/reload-2026-12-24/PRD.md: 「수용 조건」 · 「비기능」
- docs/plans/reload-2026-12-24/ARCHITECTURE.md: 「테스트 전략」

## 의도

- 채우는 수용 조건: AC-24 — 다 만든 판정 함수를 지난 세션 기록에 대 보고, 막히면 안 되는 세션의 막힘이 0건인지와 낡은 단계 줄 수를 낸다
- tdd: false — 측정 전용 step이다(`kind: "measure"`). 검증 세션이 한다. 구현 세션에 넘기지 않는다

## 작업

- 스크래치 폴더의 스크립트로 `stage_reread`의 함수를 불러, 2026-12-22 뒤에 바뀐 세션 기록의 수정 · 커밋 호출마다 판정을 댄다. 레포에는 스크립트를 남기지 않는다
- 낼 것: 막혔을 수 · 부류별(압축 없음 · 단계 끝 · 단계 줄도 구현 세션 표시도 없음) 세션 수와 막힘 수 · 막힌 표본을 읽어 센 낡은 단계 줄 수 · 세는 법 · 표본 수
- 정의라서 0인 것 · 실제로 확인된 것 · 표본이 적은 것을 나눠 적는다
- 명령 원문과 세션 글은 옮기지 않는다. 종류와 수만 `summary`와 PR 본문에 적는다

## Acceptance Criteria

- 세 부류의 막힘이 0건이다. 0이 아니면 그 표본의 꼴(종류만)을 적고 수정 step을 더한다
- `summary`에 실행한 명령과 숫자가 있다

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

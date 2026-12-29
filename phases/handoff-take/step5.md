# Step 5: measure-idle-cost

`tdd: false`(사유: 재기만 한다). `kind: "measure"`.

## 읽어야 할 파일

- docs/plans/plugin-observe-2026-12-29/PRD.md: 「비기능」의 넘겨받는 훅 줄
- plugins/claude-harness/hooks/handoff-take.sh

## 의도

- 비기능 「걸리는 시간」의 미측정을 닫는다. 훅은 모든 세션의 프롬프트마다 돈다(지휘 요청, 2026-12-30)

## 작업

- 임시 홈 · 임시 훅 기록 · 임시 지휘 자리에서 `handoff-take.sh`를 프롬프트 입력으로 상황마다 50번 부르고, 벽시계 시간의 가운데 값과 45번째 값을 잰다. 섞어서 부른다(한 상황을 몰아서 부르지 않는다)
  - ① 지휘 자리가 아님 ② 지휘 자리 · 넘길 줄 파일 없음 ③ 지휘 자리 · 받은 줄 200개(새 줄 없음) ④ 견줄 것: 지금 같은 자리에서 도는 `rule_log.py signal`
- 잰 값과 컴퓨터 이름을 뺀 조건(판 · 횟수)을 `summary`에 적고, 설계서 「우리 칸」의 비기능 줄과 ARCHITECTURE의 운영 줄을 그 값으로 고친다
- 막는 기준은 없다. 다만 ②의 가운데 값이 ④의 세 배를 넘으면 무엇이 먹는지 나눠 재고, 줄일 수 있으면 수정 step을 더한다. 세 배는 추정으로 정한 문턱이다

## Acceptance Criteria

- `summary`에 돌린 명령과 네 상황의 가운데 값 · 45번째 값이 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/handoff-take/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다.
- 셋째 PR의 일(훅 기록의 여덟째 · 아홉째 칸 · 게이트 줄 · `records.json` · 받은 사실을 쓴 기록)은 하지 않는다.

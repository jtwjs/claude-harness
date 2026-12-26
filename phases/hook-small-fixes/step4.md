# Step 4: reload-skip

`tdd: false`. 이 레포에는 새 테스트를 쓰지 않는다(ADR-072). 확인은 훅 장면으로 한다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-23
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」의 이 step 파일
- plugins/claude-harness/hooks/lib/rule_log.py의 `RELOAD_REASONS` · `RELOAD_SKIP` · `after_compact`
- docs/hook-authoring.md: 훅을 고치기 전에 읽는다. 이 파일은 고치지 않는다

## 의도

- 채우는 수용 조건: AC-23 — 냄새 목록을 늘 실리는 파일로 보고 뺐는데, 경로로 실리게 되면 압축 뒤에 사라진다

## 작업

- `RELOAD_SKIP`과 그것을 보는 두 줄을 지운다
- 다시 실을지는 `RELOAD_REASONS`만 가른다. 늘 실리는 파일은 기록의 까닭이 달라 지금도 걸러진다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포의 `verify.test`다. `verify`에 다른 칸은 없다)
- `grep -rn RELOAD_SKIP plugins scripts`가 0줄이다
- 새 장면 둘: 경로로 실린 냄새 목록은 본문이 다시 실리고, 세션 시작에 실린 것은 실리지 않는다(검증 세션)

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 장면 검사 · 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/hook-small-fixes/index.json`에 적는다(성공 `completed` + `summary` · 상한을 넘으면 `error` · 판단 불가면 `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션이 넘기기 전에 고쳐 커밋한다. 구현 세션은 고치지 않는다
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 설치된 플러그인 폴더의 훅을 고치거나 끄지 않는다. 이 step이 적은 것 말고 막는 범위를 바꾸지 않는다. 놓치는 꼴을 찾으면 고치지 말고 검증 세션에 보낸다

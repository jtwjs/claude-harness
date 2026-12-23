# Step 1: add-scenes

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md
- scripts/hook-scenes.py: 장면 표 SCENES · 준비 함수 · `bdb()`

## 의도

- 고친 뒤에만 기대대로 되는 장면을 먼저 둔다. 고치기 전에 돌려 어긋나는지 본다.

## 작업

- `scripts/hook-scenes.py`에 장면을 더한다.
  - 막는 항목 셋(protected-force-push · commit-no-verify · push-no-verify): 막히는 장면 여섯, 통과 장면(막을 옵션이 없는 평소 명령 · 따옴표로 싼 폴더 · 공백 없는 치환)
  - 훅 일곱(block-dangerous-bash · auto-format · cadence-reminder · weekly-readiness-check · prod-db-check · tdd-guard · conductor-context): 작업 폴더에 표준 모듈과 이름이 같은 파일이 있어도 훅이 평소 결과를 내는 장면. 훅을 통째로 돌린다
- 준비 함수는 기존 것을 감싸 쓴다. 기존 장면은 고치지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 새 장면이 고치기 전에는 어긋나고(통과 장면은 처음부터 맞음), 기존 장면 170개는 그대로 맞는다
- tdd: false — 이 레포는 테스트 파일을 두지 않는다(ADR-072)

## 검증 절차

1. `python3 scripts/hook-scenes.py`의 끝줄을 본다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지.
- 쌓기만 하는 기록은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서는 예외다.

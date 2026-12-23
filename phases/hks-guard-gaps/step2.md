# Step 2: fix-patterns-and-python-calls

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md
- plugins/claude-harness/hooks/deny-patterns.yaml: `reset-hard` 항목의 앞부분(따라 할 꼴)

## 의도

- step 1의 장면이 모두 기대대로 되게 한다.

## 작업

- `deny-patterns.yaml`: 세 항목의 `-C` · `-c` 값 자리에 `reset-hard`와 같은 조각을 하나씩 더한다. 다른 자리는 건드리지 않는다.
- 훅 셸 일곱 파일: 코드를 `-c`나 표준입력으로 넘기는 `python3` 호출에 `-I`를 더한다. `lib/hook-log.sh`와 `python3 <파일>` 꼴은 그대로 둔다.
- 버전 파일 둘을 0.134.1로 올린다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py` 어긋남 0
- tdd: false — ADR-072

## 검증 절차

1. 위 두 명령의 끝줄을 본다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지.
- 레포 루트 `README.md` · `CLAUDE.md`는 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서는 예외다.

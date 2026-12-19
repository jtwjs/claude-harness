# Step 4: real-env

## 읽어야 할 파일

- CLAUDE.md, docs/smv-2026-12-19/{PRD,ARCHITECTURE,ADR}.md
- `dotfiles/sync.sh`

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-4. 검증 세션이 돈다. 코드 변경 없음
- `tdd: false` 사유: ADR-072(이 레포는 테스트를 두지 않는다)

## 작업

1. 임시 HOME과 임시 복제본(브랜치 이름 main)에서 `dotfiles/sync.sh --first --yes`를 돌려 깔린 `seat.py`를 레포 파일과 비교한다. 실제 HOME을 쓰지 않는다.
2. 깔린 파일로 임시 복제본 5개의 트랙 단계를 낸다.
3. 트랙 단계를 내는 시간을 옮기기 전후로 잰다. 재는 동안 다른 명령을 돌리지 않는다.
4. 깔린 `seat.py view` · `bar`를 임시 상태 폴더로 띄워 오류가 없는지 본다.

## Acceptance Criteria

- 실행한 명령과 출력이 `phases/smv/index.json`의 `summary`에 있다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`까지만 돌린다.
2. `docs/smv-2026-12-19/ARCHITECTURE.md`의 경계 · 불변 규칙과 대조한다.
3. 결과는 검증 세션이 `phases/smv/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`dotfiles/tests/`) 수정 금지.
- 이 작업 폴더 밖에 쓰지 않는다. harness-studio 폴더는 읽기만 한다. `dotfiles/sync.sh`를 실행하지 않는다.
- `~/.claude` 아래(대화 기록 · 설정)를 읽지 않는다.
- 사람 이름 · 홈 절대 경로를 쓰지 않는다.

# Step 7: real-check

## 읽어야 할 파일

- `CLAUDE.md` · `docs/plans/dcs-2026-12-19/DESIGN-DOC.md`(정본) · `docs/plans/dcs-2026-12-19/ARCHITECTURE.md`
- `docs/plans/dcs-2026-12-19/PRD.md` 「수용 조건」 · 바뀐 파일 전부

## 의도

- 채우는 수용 조건: AC-1~7. 에이전트가 글대로 하는지는 재지 않는다(미확인: 5단계 뒤 전체 확인)

## 작업

검증 세션이 돈다. 바꿀 파일은 없다. 실행한 명령과 결과를 `summary`에 적는다. 임시 레포는 스크래치 폴더에 만들고, 보관 폴더는 `CLAUDE_HARNESS_DATA`로 임시 자리를 준다.

- AC-1: 설치 글의 `${CLAUDE_PLUGIN_ROOT}/templates/…` 경로를 모두 뽑아 파일이 있는지 본다. 템플릿에서 옛 자리 · 개인 경로를 찾는다
- AC-2: 임시 레포의 `docs/plans/<기능-날짜>/`에 `gate.py`를 닫힌 세트 · 열린 세트로 돌리고, `phases_archive.py`로 복사해 `cmp`로 견준다
- AC-3: `system-docs.md`의 네 조건과 일곱 칸 순서를 본다
- AC-4: `ship.md`의 확인 명령을 로컬 bare 원격에 `refs/pull/1/head`를 만들어 세트가 있는 sha · 없는 sha · 원격 없음으로 돌린다
- AC-5 · AC-6 · AC-7: 설계서 「테스트 계획」의 Then대로 글을 찾는다
- 진짜 사용자 설정 폴더 · 볼트 · 돈 드는 실행은 쓰지 않는다

## Acceptance Criteria

- `tdd: false` 사유: 이 레포는 테스트를 두지 않는다(ADR-072)
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- `summary`에 AC마다 명령과 결과가 있다. 못 본 것은 「미확인」으로 적는다

## 검증 절차

1. 검증 세션이 위 명령과 판정 스크립트 둘을 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`와 찾기 명령만 돌린다.
2. `docs/plans/dcs-2026-12-19/ARCHITECTURE.md`의 경계 · 불변 규칙과 대조한다.
3. 결과는 검증 세션만 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 · 새 테스트 파일 금지.
- 쌓기만 하는 기록(`docs/*-20*/` · `docs/retro/` · `docs/changes/` 지난 판 · `evals/results/` · `evals/baseline.json` · `observations.md`)은 고치지 않는다.
- `~/.claude` 아래와 볼트를 읽지 않는다. 공개 레포라 사람 이름 · 홈 절대 경로 · 이메일 · 회사 식별자를 쓰지 않는다. 사람은 「사용자」로 쓴다.
- 코드와 글에 남은 다른 ADR 번호는 이번에 고치지 않는다. 고치는 문장에 새로 ADR 번호를 달 때는 ADR-076만 쓴다.
- 설계서에 없는 것을 정해야 하면 고르지 않고 검증 세션에 묻고 멈춘다.

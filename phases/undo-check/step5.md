# Step 5: review-fixes

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/undo-check-2026-12-28/ARCHITECTURE.md: 「상세 설계」의 「부르는 법」 · 「결과 가르기」 · 「출력」만. 제목을 grep으로 찾아 그 칸만 연다
- docs/plans/undo-check-2026-12-28/PRD.md: 「수용 조건」의 AC-17 · AC-18
- scripts/undo-check.py: `main` · `same_meaning` · `report`와 파일 머리의 「못 잡는 것」

## 의도

- 새 맥락 리뷰의 지적 둘(efd83c3-1 · efd83c3-2)을 고친다. 채우는 수용 조건: AC-17 · AC-18

## 작업

- `scripts/undo-check.py`만 고친다
- 시작할 때, 첫 git 명령 앞에서 `git rev-parse --local-env-vars`가 내는 이름을 `os.environ`에서 지운다. 이 명령은 레포 밖에서도, `GIT_DIR`이 틀린 자리를 가리켜도 목록을 낸다(git 2.56.1에서 돌려 봄). 목록을 못 받으면 시작하지 않고 종료 2다
- `same_meaning`: 셸과 yaml에서 `#!`로 시작하는 줄(앞 빈칸은 뺀다)은 주석으로 빼지 않는다
- `report`: 「모름」 다음, 「안 본 파일」 앞에 「뜻이 안 바뀜」 칸을 둔다. 제목 글자는 ARCHITECTURE.md 「출력」 그대로이고, 줄은 파일 · 줄이다
- 파일 머리의 「못 잡는 것」 끝에 한 줄을 더한다: `셸과 yaml의 글 묶음 안에 있는 # 줄: 주석으로 보고 시험을 안 돌린다. 「뜻이 안 바뀜」에 자리가 나온다`
- 신호 다루기는 고치지 않는다
- tdd: false. 까닭: ADR-072(이 레포에 새 테스트를 쓰지 않는다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션의 확인: AC-17 · AC-18의 임시 복제에 돌린다. #391과 #412를 한 번에 하나씩 다시 돌려 AC-1 · AC-2 · AC-4 · AC-6을 본다

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 테스트(장면 모음 · `dotfiles/tests/` · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다
2. 결과는 검증 세션이 `phases/undo-check/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정**(`scripts/hook-scenes.py` · `dotfiles/tests/`) 금지
- `docs/hook-authoring.md`는 고치지 않는다. 그 줄의 글자는 사용자가 허락한 것이다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다

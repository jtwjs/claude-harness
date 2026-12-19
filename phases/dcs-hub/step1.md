# Step 1: hub-list

## 읽어야 할 파일

- `CLAUDE.md` · `docs/plans/dcs-2026-12-19/DESIGN-DOC.md`(정본) · `docs/plans/dcs-2026-12-19/ARCHITECTURE.md`
- `docs/plans/dcs-2026-12-19/DESIGN-DOC.md` 「이 레포에서 하는 일」 1번
- `docs/*-20*/ADR.md` 63개 · `docs/*-20*/DESIGN-DOC.md` 52개

## 의도

- 채우는 수용 조건: AC-8의 목록. 허브에 쓰는 일은 이 트랙 밖이다

## 작업

`docs/plans/dcs-2026-12-19/HUB-LIST.md` 하나만 쓴다. 다른 파일은 고치지 않는다.

- 줄은 115개다: ADR.md마다 한 줄, DESIGN-DOC.md마다 한 줄. 이 작업의 세트(`docs/plans/`)는 넣지 않는다
- 표의 칸: `| ADR 번호 | 링크 | 요약 |`
  - ADR 번호: 그 파일이 **정의한** 번호 전부(제목 `## ADR-NNN`). 다른 ADR을 가리키기만 한 번호는 넣지 않는다. 번호가 두 벌인 ADR-001~007이나 번호가 없는 파일, 설계서는 폴더 이름을 쓴다(001~007은 번호와 폴더 이름을 같이)
  - 링크: `https://github.com/jtwjs/claude-harness/blob/<40자 sha>/<경로>`. sha는 `git rev-parse 0e4faa26`의 값이다. 브랜치 이름으로 걸지 않는다
  - 요약: 무엇을 정했는지 한두 줄. 원문의 제목 · 「결정」 절(설계서는 「한 줄 요약」과 「고른 안과 버린 안」)을 읽고 쓴다. 제목을 그대로 베끼지 않는다. 꼴이 달라 그 절이 없으면 파일을 연다
- 번호와 링크는 스크립트로 뽑는다. 스크립트는 스크래치 폴더에 두고 커밋하지 않는다
- 목록 머리에 「요약은 원문 전체를 읽고 쓴 것이 아니다」를 한 줄로 쓴다
- 목록 뒤에 원문을 옮길 ARCHITECTURE 17개(설계서가 없는 폴더)를 링크만 따로 표로 적는다
- 원문이 많으므로 한 번에 열 파일쯤씩 읽고 바로 줄을 쓴다
- 🔴 공개 레포다. 요약에 사람 이름 · 회사 · 서비스 식별자 · 홈 경로를 쓰지 않는다. 원문에 그런 글자가 보이면 옮기지 말고 끝 메시지로 파일 경로만 알린다
- 표 칸 안의 `|`는 `\|`로 쓴다

## Acceptance Criteria

- `tdd: false` 사유: 이 레포는 테스트를 두지 않는다(ADR-072)
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- ADR 줄 63 · 설계서 줄 52 · ARCHITECTURE 줄 17이고, 링크가 모두 다르고, 빈 칸이 0이다
- 링크의 경로가 모두 `git cat-file -e <sha>:<경로>`로 확인된다
- `git diff --name-only`에 `HUB-LIST.md`만 있다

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

# Step 1: move-shared-parts-to-tutorial

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「결정」의 「학습용과 주간 복습」 · 「온보딩」 줄 · 「수용 조건」의 학습용을 빼는 줄
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · 「경계 · 의존 방향」 · 「코드 지도」의 PR 3 · 「상태 관리 규약」
- 옮길 원본: `plugins/claude-harness/skills/explain/`의 `assets/learn-template.html` · `references/learn-look.md` · `references/area-map.md` · `scripts/learn_path.py`
- 쓰는 쪽: `plugins/claude-harness/skills/tutorial/`의 `SKILL.md` · `assets/tutorial-template.html` · `references/arch-map.md` · `references/page-map.md`, `plugins/claude-harness/skills/request-map/SKILL.md`, `plugins/claude-harness/skills/ledger-audit/scripts/audit_path.py`

## 의도

- 채우는 수용 조건: AC-4 — 저장 경로와 장부 점검이 앞과 같은 폴더를 낸다. 학습용을 지워도 `tutorial` · `request-map` · `ledger-audit`이 앞과 같이 돌게, 셋이 쓰는 부품을 먼저 `tutorial` 폴더에 둔다. 원본은 다음 step이 지운다

## 작업

새 파일 넷을 `plugins/claude-harness/skills/tutorial/` 아래에 만든다.

1. `assets/deck-base.html`: `learn-template.html`의 `<style>` 블록 하나와 `<script>` 블록 하나를 글자 그대로 담는다. 파일 머리에 「모양 규칙은 `references/deck-look.md`. 채우는 쪽은 두 블록을 고치지 않는다」 주석 한 줄만 둔다. 화면 내용은 옮기지 않는다
   - 옮긴 뒤 CSS 주석 네 줄에서 파일 이름만 고친다. 원본 16줄의 `learn-look.md`는 `deck-look.md`로 바꾸고, 303 · 413 · 439줄에서는 `references/figure-kinds.md`를 가리키는 구절만 뺀다. 지워질 파일을 가리키는 주석이 남지 않게 한다. 다른 글자는 고치지 않는다
2. `references/deck-look.md`: `learn-look.md`에서 `tutorial-template.html`이 실제로 쓰는 것만 남긴다
   - 남길 절: 색과 글꼴 · 그림 카드 · 한 장씩 넘기기 · 지도 칸
   - 부품 표와 data 속성 표는 `tutorial-template.html`과 `tutorial/SKILL.md`의 그림 표에 나오는 것만 남긴다. 배역 · 비유 · 실물 단계 그림 · `fg-` 부품 · 용어 카드 · 문항 칸 · 체크포인트 · 도착 표 · 결과 줄은 뺀다. 계기판 · 빨간 X · 확대 창과 `data-strike` · `data-bad` · `data-vals` · `data-kind`도 두 스킬이 안 써서 빼고, 이것들에 기대는 고장 단계 줄과 예시의 계기판 줄도 같이 뺀다
   - 색 표에서 `--cast-1`~`--cast-4`와 `--new` 줄, 배역 색 줄을 뺀다
   - 「없으면 건너뛴다」 표는 한 문장으로 줄인다: 두 블록에는 이 두 스킬이 안 쓰는 문항 · 도착 표 · 배역 · 계기판 코드와 색 변수가 들어 있고, 그 칸이 없으면 건너뛴다
3. `references/area-map.md`: 원본에서 학습용만의 줄(영역 3~5개 상한의 학습용 예외 · 「한 장면」)을 뺀다. 튜토리얼과 request-map은 장 하나가 영역 하나다
4. `scripts/save_path.py`: `learn_path.py`에서 `new <slug>`와 그것이 쓰는 함수(`_say` · `_resolve` · `_read_json` · `_default_dir` · `_configured_dir` · `_second_brain` · `_same` · `_under` · `save_dir` · `_bad_name` · `_first_free`)만 옮긴다
   - 저장 폴더 · 설정 파일 · 환경 변수의 이름과 자리, 종료 코드(0 · 1 · 2), stdout에는 경로만 내는 것은 원본 그대로다. 쌓인 결과와 새 결과가 같은 폴더에 있어야 한다
   - `new`가 아닌 인자는 사용법 한 줄과 종료 2다

쓰는 쪽을 새 자리로 바꾼다. 찾은 글자: `learn-template|learn_path|learn-look|skills/explain/references/area-map|explain/references/area-map`. explain 폴더 밖, 훅과 쌓기만 하는 기록을 빼고 파일 여섯이다(`tutorial/SKILL.md` · `tutorial-template.html` · `arch-map.md` · `page-map.md` · `request-map/SKILL.md` · `audit_path.py`).

- `tutorial/SKILL.md`와 `request-map/SKILL.md`의 「학습용 틀 …」은 「넘기기 틀 `…/tutorial/assets/deck-base.html`의 `<style>` 블록과 `<script>`」로 쓴다. 튜토리얼 렌즈 이름 「학습용」은 그대로 둔다
- `audit_path.py`는 `tutorial/scripts`의 `save_path`에서 같은 세 함수를 부른다. 머리 주석의 이름도 바꾼다

`tdd: false` 까닭: 이 레포에는 새 테스트를 쓰지 않는다(하네스 레포 ADR-072).

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `deck-base.html`의 `<style>` · `<script>` 블록이 위 CSS 주석 네 줄 말고는 `learn-template.html`의 것과 글자까지 같다. 다른 줄은 정확히 네 줄이고 모두 주석이다(파이썬으로 두 블록을 뽑아 견준다)
- `git grep -nE 'learn-template|learn_path|learn-look|explain/references/area-map' -- plugins ':!plugins/claude-harness/skills/explain' ':!plugins/claude-harness/hooks'`의 출력이 0줄이다
- 임시 설정 파일을 `CLAUDE_EXPLAIN_LEARN_CONFIG`로 주고 `save_path.py new demo`를 부르면, 같은 설정의 `learn_path.py new demo`와 stdout · 종료 코드가 같다. `new ../x`는 둘 다 종료 2다. 설정의 폴더가 임시 `CLAUDE_CONDUCTOR_CONFIG`의 `secondBrain.path` 안이면 둘 다 그 폴더에 쓰지 않는다
- `audit_path.py <임시 git 레포> <임시 폴더>`가 종료 0이고 경로 한 줄을 낸다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 문법 검사만 돌려도 된다.
2. 아키텍처 체크리스트 대조: `ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」.
3. 결과는 검증 세션이 `phases/drop-learn-html/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/absorb-log.md` · `docs/plans/` · `phases/*/`)은 고치지 않는다. 옛 이름을 셀 때 이 파일들을 뺀다.
- `~/.claude` 아래와 `~/.local/share/claude-harness` 아래를 읽거나 고치지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `plugins/claude-harness/hooks/**`는 다른 트랙의 파일이라 고치지 않는다.

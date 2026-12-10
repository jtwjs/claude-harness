# Step 1: learn-path-review

## 읽어야 할 파일

- CLAUDE.md, docs/elq-2026-12-10/{PRD,ARCHITECTURE,ADR}.md
- `plugins/claude-harness/skills/explain/scripts/learn_path.py` (지금 `new` · `wrong` · `list` 꼴을 따른다)
- `hooks/tests/explain-learn-path.sh` (이 step의 테스트. 검증 세션이 쓴다)

## 의도

- 채우는 수용 조건: AC-11 — 헤드리스 저녁 루틴이 지난 학습 문항(3일 · 7일 전)과 틀린 목록을 날짜 계산 없이 받게 한다(ARCHITECTURE 「ADR 문턱을 못 넘은 기술 결정」 `review-pick`)

## 작업

- `learn_path.py`에 하위 명령 `review`를 더한다. 인자는 없다(인자가 있으면 지금처럼 사용법 오류 종료 2)
- 저장 폴더는 지금 `save_dir()`로 정한다. `None`이면 종료 1(지금 꼴 그대로)
- 출력(stdout, 한 줄에 하나, 탭으로 나눔):
  1. `past\t<절대 경로>`: 오늘(`datetime.date.today()`)에서 3일 전 날짜로 시작하는 학습용 HTML(`YYYY-MM-DD-*.html`, `LEARN_RE`에 맞는 `.html`) 중 파일 글에 `class="q"`가 든 것. 이름 순, 여러 개면 여러 줄. 3일 전 후보가 하나도 없으면 7일 전 날짜로 같은 꼴. 둘 다 없으면 이 줄은 없다
  2. `wrong\t<절대 경로>`: 저장 폴더의 틀린 목록(`*.wrong.md` · `*.wrong-N.md`, `LEARN_RE`에 맞는 것) 중 이름 순 마지막 하나. 없으면 이 줄은 없다
- 후보가 없어도 종료 0. 저장 폴더가 없으면(아직 안 만듦) 출력 없이 종료 0. 폴더를 만들지 않는다
- 파일을 읽지 못하면(권한 등) 그 파일만 건너뛴다
- 모듈 독스트링 Usage · Exit 줄과 사용법 오류 문구에 `review`를 더한다
- 고정 규칙(지금 독스트링): 「설정 파일 두 개는 읽기만 한다. 저장 폴더 밖에는 아무것도 만들지 않는다.」 `review`는 아무것도 만들지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since <테스트 커밋 sha>^` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 「필요한 테스트」 3(나머지 기능은 정상 작동 하나)
  - 비정상 입력: 해당 없음: 같은 이유
  - 실패 경로: 해당 없음: 같은 이유
  - 상태 전이: 해당 없음: 같은 이유
  - 동시성: 해당 없음
- 정상 작동: `learn_review_picks_3day_and_wrong` — 오늘 · 3일 전(퀴즈 있음) · 3일 전(퀴즈 없음) · 7일 전 HTML과 틀린 목록 둘이 있으면, 출력이 정확히 `past\t<3일 전 퀴즈 있는 HTML>` · `wrong\t<이름 순 마지막 틀린 목록>` 두 줄이고 종료 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/elq-2026-12-10/ARCHITECTURE.md` 불변 규칙(세컨드브레인 밖 읽기만).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/elq/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `new` · `wrong` · `list`의 동작과 출력을 바꾸지 않는다.

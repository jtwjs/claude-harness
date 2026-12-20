# Step 4: review-call

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/rvw-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-2, AC-6, AC-10, AC-15
- docs/plans/rvw-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-1, R-2, R-7, R-8 · 「상세 설계」의 `review_call.py`
- docs/plans/rvw-2026-12-20/ADR.md: `ledger-scope` · `second-review` · `verify-after-fix`
- plugins/claude-harness/skills/sdd/scripts/judge_call.py(따라야 할 패턴)
- plugins/claude-harness/scripts/rule_index.py: `paths:`를 맞추는 함수
- plugins/claude-harness/hooks/lib/review_status.py(step 2): 기록과 보고 파일의 이름
- plugins/claude-harness/hooks/lib/review_kind.py(step 1)

## 의도

- 채우는 수용 조건: AC-2, AC-6, AC-10, AC-15 — 부르는 글을 스크립트가 만든다

## 작업

- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(훅 · 규칙 재설계 때까지 테스트를 걷어 낸다)). 장면 실행은 step 8이 한다
- 만들 파일: `plugins/claude-harness/skills/sdd/scripts/review_call.py`
- 쓰는 법: `review_call.py --base <ref> [--docs <설계 폴더>] [--human-ok]`. 종류만 보는 `--kinds`도 둔다. `--kinds`는 종류마다 파일과 필요한 체크를 낸다
- 리뷰할 범위는 `<ref>`와 갈라진 곳부터 HEAD까지다. 커밋하지 않은 변경이나 안 올린 새 파일이 있으면 종료 2로 멈추고 이름을 적는다
- 설정은 `<ref>`의 `.claude/harness.json`에서 읽는다. 가드와 같은 답을 내려는 것이다
- 부를 리뷰를 정하는 차례: 코드 파일이 있고 HEAD에서 첫 리뷰가 안 돌았으면 첫 리뷰 · 첫 리뷰가 HEAD에서 돌았고 검증이 필요한데 HEAD에서 안 돌았고 이어 적지도 않았으면 검증 · 글 파일이 있고 HEAD에서 글 리뷰가 안 돌았으면 글 리뷰. 코드와 글은 같이 낼 수 있다
- 글 하나의 꼴은 `=== <에이전트 이름> ===` 줄 뒤에 값 줄이다: `ROLE`(첫 리뷰 · 검증 · 글 리뷰) · `ROUND` · `COMMIT`(40자) · `SCOPE` · `ROOT` · `CRITERIA`(기준 파일의 절대 경로) · `DIFF`(줄 번호를 붙인 diff 파일) · `FILES` · `LEDGERS`(닿은 장부 또는 「장부 없음」) · `ADR`(파일 경로 또는 「못 찾음」) · `NEXT`(쓸 첫 번호). `design-reviewer`에는 `MODE: 글 리뷰`를 더하고 `ROLE`은 뺀다
- 검증의 글에는 `FIRST REPORT`와 `OPEN`(남은 지적 파일)의 경로만 싣는다. 지적의 글과 개수는 싣지 않는다. 위험한 파일을 `FILES`의 앞에 둔다
- 첫 리뷰의 보고 첫 줄이 지금 브랜치와 HEAD가 아니면 검증의 글을 내지 않고 종료 2로 멈춘다
- 회차: 기록의 `reviews`에서 역할마다 센다. 그 종류의 바뀐 파일이 0개였던 실행은 안 센다. 2회차부터 `DIFF`와 `FILES`는 그 역할이 앞서 실제로 본 커밋부터의 차이다. 앞 커밋이 조상이 아니면 전체를 낸다. 처음으로 위험한 경로에 닿아 도는 첫 검증은 PR의 코드 변경 전체를 본다
- 세 번을 다 썼으면 글 대신 `부르지 않는다: 3회를 다 썼다. 사람에게 묻는다`를 낸다. `--human-ok`면 한 번 더 낸다. 도움말에 「사용자가 한 번 더 보라고 답한 때만 붙인다」를 적는다
- `--verify`: 설정이 `manual`이어도 검증의 글을 낸다. 끝 훅이 `posted: true`를 적은 줄만 그 커밋에서 돈 것으로 본다
- 닿은 장부: `.claude/rules/`의 `frontend*.md` · `backend*.md` · `operations.md` 가운데 `paths:`가 바뀐 코드 파일에 맞는 것이다. 맞추기는 `rule_index.py`의 함수를 가져다 쓴다. 새로 짜지 않는다
- ADR: `--docs`가 없으면 `phases/*/index.json`의 `docs`를 본다. 여럿이면 종료 2로 묻는다. 작업 폴더에 `ADR.md`가 없으면 갈라진 곳부터 HEAD까지의 커밋에서 그 파일을 지운 커밋의 부모를 찾아 꺼내고, git 폴더의 `claude-harness/` 아래에 적어 그 경로를 낸다. 폴더를 지운 뒤라면 `docs/plans/*/ADR.md`를 지운 커밋에서 찾는다
- git은 `judge_call.py`처럼 인덱스를 다시 쓰지 않고, 경로를 글자 그대로 보고, 이름 바꾸기를 끄고 부른다. diff 파일은 종류와 역할마다 이름을 달리한다
- 같은 코드를 두 번 쓰지 않는다. `judge_call.py`의 `numbered`는 가져다 쓴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. `verify.typecheck`와 `verify.build`는 비어 있다)
- 임시 레포에서 `--kinds`와 기본 호출을 돌린 출력, 세트를 지운 커밋이 머리인 브랜치에서 ADR 경로가 나온 출력을 끝 메시지에 적는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. 자기가 만든 스크립트를 임시 폴더에서 손으로 돌려 보는 것은 된다.
2. ARCHITECTURE 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/rvw-review/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 추가 금지.
- 루트 `CLAUDE.md`와 `.claude/rules/`는 고치지 않는다. `CLAUDE.md`는 사용자가 검증 세션에 직접 말한 뒤 검증 세션이 고친다.
- 다른 트랙의 파일(`hooks/hypothesis-gate.sh` · `hooks/lib/ledger.py`)과 버전 파일은 고치지 않는다.
- 쌓기만 하는 기록(`docs/absorb-log.md` · `.claude/observations.md` · `docs/plans/` · `phases/`)은 이름을 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다.
- 공개 레포다. 사람 이름 · 회사 식별자 · 실제 컴퓨터 경로를 쓰지 않는다.
- 훅에 거절당하면 거절문에 있는 꼴로 한 번만 다시 부르고, 또 거절당하면 멈추고 검증 세션에 알린다.

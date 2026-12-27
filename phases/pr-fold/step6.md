# Step 6: real-run

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md · `.claude/rules/non-obvious-patterns.md`
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-pr-fold-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」 전부
- docs/plans/plugin-pr-fold-2026-12-27/ARCHITECTURE.md: 「테스트 전략」 · 「불변 규칙」
- `phases/pr-fold/step1.md` ~ `step5.md`의 AC

## 의도

- 채우는 수용 조건: AC-4 ~ AC-10 · AC-12 ~ AC-16의 마지막 확인. AC-1 · AC-3은 PR을 올린 뒤, AC-2는 지휘가 확인해 알려 준다

## 작업

검증 세션이 돌린다. 바꿀 파일은 없다.

1. 스크래치의 가짜 설정 · 저장소 · 장부로 `queue` → 대기 줄 → `rule_candidates.py`를 이어 돌린다. `queue`가 적은 줄의 후보를 새 명령이 글자 그대로 읽는지 본다
2. AC-6 · AC-13의 까닭마다 출력과 종료 코드를 `summary`에 적는다
3. AC-7: `gh pr list --state merged --limit 100 --json number,mergedAt,body`로 옛 PR의 후보 줄이 나오는지 본다. 개수만 적는다
4. AC-10: 채우지 않은 틀 둘을 머지 가드의 세는 함수에 넣는다
5. 실제 자료: 지휘 설정의 `hubFiles`가 비어 있을 때 명령이 「설정 없음」이나 「이 레포의 허브가 설정에 없음」을 내는지는 지휘에 청해 돌린 출력으로 본다. 이 세션은 지식 저장소를 읽지 않는다. 못 받으면 「실제 자료로 못 봄: 이유」를 적는다

## Acceptance Criteria

- `summary`에 돌린 명령과 결과가 있다
- `bash scripts/syntax-check.sh` 종료 0
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 검증 절차

1. 검증 세션이 위 AC를 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`와, 자기가 만든 임시 폴더의 가짜 자료로 명령을 돌려 보는 것까지 한다
2. `ARCHITECTURE.md`의 경계 · 불변 규칙과 견준다
3. 결과는 검증 세션이 `phases/pr-fold/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 것 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 실제 지휘 설정 · 지식 저장소 · 장부로 명령을 돌리지 않는다. 가짜 자료는 `CLAUDE_CONDUCTOR_CONFIG`로 가리킨다
- 커밋은 경로를 지정한다. `git commit -am`과 bare `git stash`를 쓰지 않는다
- 공개 레포다. 사람 이름 · 실제 경로 · 지휘 자리나 지식 저장소의 내용을 쓰지 않는다

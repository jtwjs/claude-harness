# Step 3: measure-and-real-run

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-14 · AC-15

## 의도

- 채우는 수용 조건: AC-14 · AC-15. 옮기기 전후를 같은 명령으로 재고, 훅을 진짜로 불러 본다

## 작업

검증 세션이 돈다. 파일을 고치지 않는다.

- 단계에 들어갈 때 읽는 글의 바이트를 앞뒤로 잰다. 앞은 `git show origin/main:<파일> | wc -c`, 뒤는 `git show HEAD:<파일> | wc -c`다. 줄은 넷이다: 계획 · 구현(혼자 · 나눔) · 리뷰(코드만 바뀜 · 글이 바뀜) · 작은 일
- 가린 대화 기록을 임시 폴더에 만들어 `stage-reread.sh`를 부른다: 리뷰 단계에서 압축 뒤 `review.md`만 읽음 → 종료 2와 빠진 글 둘 · 셋 다 읽음 → 종료 0 · 구현 단계에서 `implement.md`만 읽음 → 종료 2
- 옮긴 글을 새 맥락이 찾아가는지는 리뷰 단계의 글 시험(`test-reader`)이 본다

## Acceptance Criteria

- 명령과 결과가 `summary`에 있다
- `kind: "measure"`, `tdd: false`(사유: 측정만 한다)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `docs/absorb-log.md` · ADR)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/.claude/rules/**` · `CLAUDE.md.tmpl`)은 고치지 않는다

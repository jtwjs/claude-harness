# Step 4: readme-and-version

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/ppg-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-16
- docs/plans/ppg-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-7 · 「배포와 롤백」
- docs/plans/ppg-2026-12-20/ADR.md: push 검사 방법
- README.md의 훅 표 · 「모든 레포에서 도는 훅」 · 「필요한 것」 줄 · .claude-plugin/marketplace.json · plugins/claude-harness/.claude-plugin/plugin.json · .claude/harness.json

## 의도

- 채우는 수용 조건: AC-16. 깐 사람이 읽는 글과 버전을 맞춘다

## 작업

- README 훅 표에 `identifier-session`(세션 시작)과 `identifier-pre-push`(git push 직전, git이 부름)를 더하고 `identifier-check` 줄을 지금 동작으로 고친다. 훅 개수를 적은 글(「훅 10개」 등)을 실제 수에 맞춘다
- README에 사람이 알아야 할 것 세 줄을 쓴다: 목록 파일이 있으면 Claude 세션의 환경에 git 설정이 들어간다 · 잘못 막히면 Claude 밖에서 새로 연 터미널에서 push한다 · 레포의 git 설정에서 pre-push 이벤트를 꺼 두었어도, 그 레포가 git 설정으로 건 pre-push 훅이 Claude 세션에서는 다시 돈다
- 버전 셋을 같은 값으로 올린다. 값은 검증 세션이 넘김 메시지에 적는다(머지할 때 main의 다음 번호)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 버전 파일 셋의 값이 같다 · README의 훅 개수와 `hooks.json` · 새 파일이 맞는다
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 검증 절차

1. 구현 세션은 커밋 전에 `bash scripts/syntax-check.sh`만 돌린다(문법 검사다). 장면은 검증 세션이 임시 레포와 지어낸 목록으로 돌린다. 실제 원격에 push하지 않는다
2. 검증 세션이 ARCHITECTURE 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/ppg-push-check/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 만들기 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 사용자의 git 전역 설정 · 레포의 git 설정 · `.claude/rules/` · `CLAUDE.md`를 고치지 않는다
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 실제 식별자를 쓰지 않는다. 검사를 비껴가는 명령 꼴은 코드의 정규식과 알림에 꼭 필요한 만큼만 쓰고, 주석 · 커밋 글에는 종류로만 쓴다

# Step 1: pre-push-check

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/ppg-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-13
- docs/plans/ppg-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-3 · R-4 · 「본체를 부르는 꼴」 · 「pre-push가 보는 것」 · 「알림」
- docs/plans/ppg-2026-12-20/ADR.md: 이미 나간 커밋의 기준
- plugins/claude-harness/hooks/lib/identifier_check.py(특히 `Checker` · `check_push` · `scan_log` · `report`) · plugins/claude-harness/hooks/identifier-check.sh · plugins/claude-harness/hooks/lib/hook-log.sh

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-13. git이 알려 준 것을 검사하는 본체를 만든다

## 작업

- `plugins/claude-harness/hooks/lib/identifier_check.py`에 부르는 꼴을 더한다: `--pre-push --list <목록> --home <홈> <원격 이름> <원격 URL>`. 표준 입력은 git이 준 줄 `<로컬 ref> <로컬 sha> <원격 ref> <원격 sha>`다. 종료 0 통과 · 2 막음
- 줄마다: 지우는 줄(로컬 sha가 모두 0)은 넘어간다 · 원격 sha가 모두 0이면 원격 ref의 이름(`refs/heads/` · `refs/tags/` 뒤)을 본다 · 주석 달린 태그는 태그 글을 보고, 태그가 태그를 가리키면 끝까지 따라간다 · 커밋은 지금의 `git log … -p`와 `scan_log`로 본다
- 빼는 커밋: `--remotes=<원격 이름>`과, 원격 sha 가운데 로컬에 있는 것. 원격 URL이 그 원격에서 받아 오는 URL(`git remote get-url <원격 이름>`)과 다르면 `--remotes=`로 빼지 않는다. 원격 이름 자리에 URL이 오는 경우(이름 없이 push)도 같다
- 목록 파일이 없거나 못 읽으면 막는다. git 명령 실패 · 못 읽는 줄 · 예외도 막는다
- 홈 경로는 환경의 `HOME`이 아니라 `--home` 값으로 본다
- `plugins/claude-harness/hooks/identifier-pre-push.sh`(새로): `docs/hook-authoring.md` 머리 주석 틀을 채운다. 인자와 표준 입력을 본체에 그대로 넘기고, 훅 기록에 `identifier-pre-push`로 pass · blocked · error · nopython 중 하나를 남긴다. python3이 없으면 경고 한 줄을 쓰고 종료 0이다
- 알림은 설계서의 까닭 · 다음 일 표(PRD 「상황별 동작」)를 따른다: 커밋에 걸림 · 이름에 걸림 · 오류 · 목록 파일이 없어짐. 낱말 원문은 쓰지 않는다. 걸린 이름도 `redact`로 가린다
- `mask_quotes` · `_heredoc_delim` · `strip_prefix`의 동작은 바꾸지 않는다(`lib/worktree_session.py`가 가져다 쓴다)
- 명령 검사 쪽(`scan_command` 아래)은 이 step에서 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션 장면: 임시 bare 레포에 설정 훅으로 걸어 깨끗한 push 통과 · 식별자가 든 커밋 · 메시지 · 태그 글 · 새 이름 막힘 · 다른 원격에만 있던 커밋 막힘 · 삭제 통과 · 목록 없음 막힘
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

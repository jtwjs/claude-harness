# Step 9: never-drop-a-push

## 읽어야 할 파일

- plugins/claude-harness/hooks/lib/identifier_check.py: `runs_push` · `drop_comments` · `command_texts` · `heredocs` · `has_shell` · `skip_word`
- docs/plans/ppg-2026-12-20/ARCHITECTURE.md: 「명령 검사」

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-9 · AC-12. 리뷰 3회차 지적을 고친다
- 원칙: 주석을 빼거나 글을 바꿔 읽는 것은 push를 더 찾는 데만 쓴다. 원문에서 보이는 push를 없애지 못한다

## 작업

1. `runs_push`는 원문에서 본 것과 주석을 뺀 글에서 본 것을 합친다. 원문에서는 조각의 첫 낱말이 git이고 하위 명령이 push일 때만 센다(주석에만 있는 push는 지금처럼 지나간다)
2. 건너뛰는 글자: push를 돌린다고 판정하지 못해도, gh 글 명령이 없고 따옴표를 뗀 글에 git과 push 낱말이 있으면 다섯 종류를 찾는다. 대가로 커밋 메시지에 push 글자가 있고 훅을 끄는 옵션이 붙은 커밋이 막힌다. 안내(-F)는 이미 있다
3. heredoc 본문을 셸 글로 읽는 것은, 그 heredoc을 받는 조각이나 그 뒤 파이프가 셸일 때만이다. 같은 줄의 다른 명령에 셸 이름이 있는 것은 세지 않는다. gh 본문과 커밋 메시지가 전과 같이 지나간다
4. 주석 줄마다 글 전체를 다시 읽는 것은, 간단히 고칠 수 있으면 한 번만 읽게 한다. 코드가 크게 늘면 두고 알려 달라

고치지 않는 것: 훅 없는 세션에서 명령 글자로 push를 알아볼 수 없는 꼴(변수에 담은 git 등). 남는 구멍에 적었다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션이 재현 장면 세 회차 · 장면 95줄 · 전후 비교 전체 · 749개 · gh 글 312건 · 실제 세션을 다시 돈다
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 금지사항

- step 3의 금지사항과 같다

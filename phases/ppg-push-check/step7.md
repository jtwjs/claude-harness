# Step 7: skip-word-scope

## 읽어야 할 파일

- docs/plans/ppg-2026-12-20/ARCHITECTURE.md: 「명령 검사」 · 「pre-push가 보는 것」
- plugins/claude-harness/hooks/lib/identifier_check.py: `skip_word` · `shows_push` · `is_push_command` · `blind_shell` · `fetch_hint` · `TAG_OR_DELETE`

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-9 · AC-10 · AC-12. 리뷰 2회차 지적을 고친다
- 꼴을 더하지 않고 예외를 걷는다. 규칙은 한 문장이다: push를 돌리는 명령에 건너뛰는 글자가 보이면 막는다

## 작업

1. 건너뛰는 글자: 「push를 돌리는 명령인가」를 한 곳에서 정하고 모든 판정이 그것을 쓴다
   - 돌린다: 셸이 git push를 돌린다(명령 치환 · 셸에 넘기는 글 포함). 또는 셸에 넘기는 글을 읽을 수 없는데 git과 push 글자가 있다. gh 글 명령이 같이 있어도 같다
   - 돌리면 명령 글자 전체(원문과 따옴표를 뗀 글)에서 다섯 종류를 찾는다
   - 안 돌리면 낮은 단계 전송 명령만 본다. gh 글 명령은 전과 같이 지나간다. git이 아닌 도구의 push는 push가 아니다
   - 커밋 메시지에만 push 글자가 있는 git commit에 건너뛰는 글자가 있는 경우는 전처럼 막아도 되고 지나가도 된다. 더 단순한 쪽을 고르고 알린다. 다만 전에 식별자를 막던 입력이 새면 안 된다
   - 이 정리로 안 쓰게 된 코드는 지운다
2. 알림: 원격에 못 물었는데 걸렸으면 「원격에 묻지 못해 이미 나간 커밋인지 모른다. 한 번 다시 부르고 또 나면 사람에게 알린다」로 가른다. 「git fetch」는 원격이 앞서 있을 때만 낸다
3. 훅 없는 세션: 태그와 삭제 안내는 push 조각의 인자에서만 찾는다. here-string으로 셸에 넘기는 글, 따옴표 없는 heredoc 본문의 명령 치환, gh 글 명령과 같이 있는 셸 heredoc 안의 push도 push로 본다

고치지 않는 것: 묻는 중에 push가 강제로 끝나면 남는 ssh, 글자를 조각내 숨긴 push.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션: 재현 장면 1 · 2회차 전부 · 장면 95줄 · push와 gh 글이 같이 있는 명령을 더한 전후 비교 · 749개 새로 막힘 14 이하 · gh 글 312건 전후 같음 · 실제 세션 · 이번 고침에 한정한 리뷰 한 번
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 금지사항

- step 3의 금지사항과 같다

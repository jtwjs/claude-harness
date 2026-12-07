# Step 6: review-fix-2

## 읽어야 할 파일

- plugins/claude-harness/skills/explain/assets/learn-template.html 145-150줄(지도 행 CSS) · 342줄 부근(지도 안내 글)
- plugins/claude-harness/skills/tutorial/assets/tutorial-template.html 133-135줄(전체 지도 그림 채움 주석 · 제목)
- `phases/tv4/index.json`의 `reviews` 마지막 회차 `issues`

## 의도

- 채우는 수용 조건: AC-8 — 새 맥락 code-reviewer가 찾은 것. 체크 칸을 감싸던 `<label>`을 지우면서 그 선택자에 걸린 질문 글 모양(굵기 · 크기 · 남은 폭 채우기)까지 풀렸다. 체크 칸만 빼고 지도 행 모양은 전과 같게 되돌린다. 작은 제안 둘도 같이 고친다

## 작업

두 파일만 고친다.

1. `explain/assets/learn-template.html` 148줄 `.map label { … }`을 `.map .map-q { flex: 1; font-weight: 600; font-size: .95rem; line-height: 1.5; }`로 바꾼다. 149줄 `.map input { … }`은 지운다
2. 같은 파일 지도 안내 글 「왼쪽 지도 칸에서 지금 어느 층인지 보여요.」를 「지도 칸에서 지금 어느 층인지 보여요.」로 바꾼다(폰 폭에서는 위 띠라 「왼쪽」이 틀린다)
3. `tutorial/assets/tutorial-template.html` 전체 지도 그림 채움 주석(133줄) 끝에 한 문장을 더한다: 「What 장이 없으면 아래 제목의 「What →」을 지운다.」

## Acceptance Criteria

- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- 아래 `L=plugins/claude-harness/skills/explain/assets/learn-template.html` · `T=plugins/claude-harness/skills/tutorial/assets/tutorial-template.html`
- `grep -cE '\.map (label|input)' $L` 가 0 · `grep -c '\.map \.map-q { flex: 1; font-weight: 600' $L` 가 1
- `grep -c '왼쪽 지도 칸' $L` 가 0
- `grep -c 'What 장이 없으면' $T` 가 1
- JS 문법: `awk '/<script>/{f=1;next}/<\/script>/{f=0}f' $L > "$TMPDIR/lt.js" && node --check "$TMPDIR/lt.js"` 종료 0
- 모양(검증 세션이 브라우저로): 질문을 채운 틀의 `#map` 첫 행에서 `.map-q` 굵기 600 · 링크가 행 오른쪽 끝에 붙는다(트랙 시작 틀과 같은 자리)
- 범위: `git diff --name-only <step 6 시작 sha>` 가 이 두 파일뿐(상태 파일 제외)
- tdd: false 이유: CSS 한 줄 · 글 두 문장이다. 「필요한 테스트」 (가)~(바)에 드는 동작이 없다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 위 세 자리 밖을 고쳐야 하면 고치지 않고 검증 세션에 이유를 보내고 멈춘다.

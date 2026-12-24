# Step 2: key-docs

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- phases/board-keys/step1.md 「작업」 (키의 뜻 표)
- dotfiles/README.md: 「아래 칸의 키:」로 시작하는 줄
- dotfiles/herdr/seat/HERDR-CHECK.md: 16 · 17 · 18 · 19 · 20 · 21번

## 의도

- step 1에서 바뀐 키를 사람이 읽는 두 글에 맞춘다. 글이 옛 키를 말하면 그 글대로 점검한 사람이 탭을 못 찾는다

## 작업

- `dotfiles/README.md` 「아래 칸의 키」 줄을 step 1의 표대로 고친다
  - 탭은 Tab · Shift+Tab만 적는다. `→` · `←`는 들어가기 · 나오기로 적는다
  - PgUp · PgDn은 뺀다
  - 메모리 탭은 세 층(프로젝트 · 노트 · 문서)과 층마다의 키를 적는다
- `dotfiles/herdr/seat/HERDR-CHECK.md`
  - 좌우 방향키로 탭을 옮기는 「하는 법」(17번의 `←` 한 번)을 Tab · Shift+Tab으로 고친다
  - 19 · 20 · 21번의 「하는 법」 · 「통과」에 → · ← · 문서 층을 더한다. 통과 문장은 step 1의 표에 있는 결과만 쓴다
  - PgDn을 누르라는 줄은 ↑ ↓로 바꾼다. 키 자체는 계속 먹지만 사용자 자판에 그 키가 없다
- 두 글 밖은 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- `grep -nE 'PgUp|PgDn|앞 탭' dotfiles/README.md dotfiles/herdr/seat/HERDR-CHECK.md`에서 README는 0줄이고, HERDR-CHECK에는 좌우 방향키로 탭을 옮기라는 줄이 없다
- `tdd: false` 사유: 글만 바꾼다. 이 레포는 테스트를 두지 않는다(ADR-072)

## 검증 절차

1. 검증 세션이 위 명령과 판정 스크립트를 돌리고, 글의 키를 step 3의 실제 화면과 맞대 본다
2. 결과는 검증 세션이 `phases/board-keys/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래를 읽지 않는다
- 글에 실제 메모리 노트의 제목 · 내용, 실제 프로젝트 이름, 홈 경로를 싣지 않는다

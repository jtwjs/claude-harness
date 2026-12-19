# Step 3: old-records

## 읽어야 할 파일

- CLAUDE.md, docs/smv-2026-12-19/{PRD,ARCHITECTURE,ADR}.md
- `docs/smv-2026-12-19/DESIGN-DOC.md` 「10. 상세 설계」의 「지난 기록에 덧붙이는 꼴」

## 의도

- 채우는 수용 조건: AC-6. 지난 기록만 읽은 사람도 상태판의 지금 자리를 안다
- `tdd: false` 사유: ADR-072(이 레포는 테스트를 두지 않는다)

## 작업

1. 설계서 표의 25곳에 덧붙인다. 파일과 줄 번호는 그 표가 정본이다(main 623375bb 기준).
   - 보통 줄: 상태판을 harness-studio에 둔다는 말 바로 뒤에 `(2026-12-19 dotfiles/로 옮김, ADR-075)`. 그 자리에 넣으면 무엇이 옮겨졌는지 흐려지면 `(상태판은 2026-12-19 dotfiles/로 옮김, ADR-075)`로 쓴다
   - 표의 줄: 그 말이 있는 칸 안에 넣는다. 행 끝이나 마지막 칸에 넣지 않는다. 마지막 칸은 결정 주체다
   - 그림(`ARCHITECTURE.md:22` · `DESIGN-DOC.md:69` · `:84`): 그림은 고치지 않고 닫는 울타리 바로 아래에 한 줄 `상태판은 2026-12-19 dotfiles/로 옮겼다(ADR-075).`
   - `docs/mrg-2026-12-18/ADR.md:37` · `docs/retro/2026-12-19-mrgi-seat.md:20`: `docs/decisions.md` 뒤에 `(harness-studio a8e922f에 있음)`도 더한다
2. 옛 글자는 한 자도 지우거나 바꾸지 않는다.

## Acceptance Criteria

- `git diff --word-diff=porcelain <이 step 앞 커밋> -- docs/mrg-2026-12-18 docs/rot-2026-12-19 docs/retro`에 지운 낱말(`-`로 시작하는 글 줄)이 없다. 덧붙임이 낱말에 붙어 지움으로 잡히면 검증 세션이 글자 단위로 다시 본다
- 새 줄에서 `ADR-075`가 25곳이다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`까지만 돌린다.
2. `docs/smv-2026-12-19/ARCHITECTURE.md`의 경계 · 불변 규칙과 대조한다.
3. 결과는 검증 세션이 `phases/smv/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`dotfiles/tests/`) 수정 금지.
- 이 작업 폴더 밖에 쓰지 않는다. harness-studio 폴더는 읽기만 한다. `dotfiles/sync.sh`를 실행하지 않는다.
- `~/.claude` 아래(대화 기록 · 설정)를 읽지 않는다.
- 사람 이름 · 홈 절대 경로를 쓰지 않는다.
- 지난 기록을 고치는 것은 이 25곳만 허락됐다(ADR-075 결정 4).

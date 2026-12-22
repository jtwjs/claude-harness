# Step 5: ledger-docs

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/tab-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-22
- docs/plans/tab-2026-12-22/ARCHITECTURE.md: 「상세 설계」의 「지휘 장부의 새 칸과 명령 (PR ① · ②)」 · 「탭 틀과 키 (PR ①)」
- `plugins/claude-harness/skills/conductor/references/ledger.md`: 통째로(짧다)
- `dotfiles/README.md`: `seat.py` · `sv` · `sb`가 든 줄(grep으로 찾는다)
- `.claude/rules/non-obvious-patterns.md`

## 의도

- 채우는 수용 조건: AC-5 · AC-22 — 지휘가 새 명령을 쓰는 법을 지휘 스킬의 글에서 찾을 수 있어야 제목이 실제로 붙는다
- `tdd: false`. 사유: 이 레포에는 자동 테스트가 없다(하네스 레포 ADR-072). 새 테스트 파일을 만들지 않는다

## 작업

바꿀 파일은 둘이다: `plugins/claude-harness/skills/conductor/references/ledger.md` · `dotfiles/README.md`.

- `ledger.md`의 「언제 무엇을 부르나」 표(`add 부탁` · `add 약속 --date`가 있는 표)의 두 줄을 고치고 한 줄을 더한다. 뒤 칸의 글자만 바꾸고 앞 칸은 그대로 둔다
  - 부탁 줄의 뒤 칸. 지금 글자: `` `add 부탁` `` → 새 글자: `` `add 부탁 --title "<한 줄 제목>"` ``
  - 약속 줄의 뒤 칸. 지금 글자: `` `add 약속 --date` `` → 새 글자: `` `add 약속 --date --title "<한 줄 제목>"` ``
  - 더할 줄(약속 줄 바로 아래). 앞 칸: `이미 적은 부탁 · 약속에 제목이 없다` / 뒤 칸: `` `title <번호> "<한 줄 제목>"`. 줄을 고치지 않고 제목 줄을 덧붙인다 ``
- 같은 글의 그 표 아래에 세 줄을 더한다
  - `- 제목은 상태판 아래 칸의 지휘 대기 탭에 한 줄로 보이는 글이다. 제목만 읽고 무슨 일인지 알게 쓴다`
  - `- 제목이 없는 줄은 글의 앞부분이 잘려 보인다`
  - `- 제목을 다시 붙이면 뒤의 것이 보인다. 닫힌 줄 · 없는 번호 · 부탁이나 약속이 아닌 줄에는 붙지 않는다(종료 2)`
- 표의 칸 수와 머리는 지금 표에 맞춘다. 지금 표의 칸이 둘이 아니면 지금 칸에 맞춰 넣고, 끝 메시지에 그 사실을 적는다
- `dotfiles/README.md`: `sv` 줄의 설명 「보는 칸(내 일과 지난 일)」을 「보는 칸(탭: 상태판 · 지휘 대기)」으로 고치고, 지휘 자리 절에 키 한 줄을 더한다: `- 아래 칸의 키: Tab · → 다음 탭, Shift+Tab · ← 앞 탭, ↑ ↓ · PgUp PgDn 넘겨 보기, 숫자는 첫 탭에서 그 줄의 Inbox 스레드 열기, q 끝`
- 이 PR에서 실수 원장 글 · `--miss`는 적지 않는다. PR ②가 한다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. `verify.typecheck` · `verify.build`는 이 레포에 없다
- 새 테스트 파일이 없다(ADR-072)
- `grep -n 'title' plugins/claude-harness/skills/conductor/references/ledger.md`에 `--title`과 `title <번호>` 줄이 있다
- `ledger.md`의 표에서 줄마다 칸 수가 머리와 같다
- `dotfiles/README.md`의 `sv` 줄에 「지휘 대기」가 있다
- `git diff --numstat`의 바뀐 파일이 위 둘뿐이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `bash scripts/syntax-check.sh`와 위 확인 명령을 돌려 봐도 된다(문법 검사이고, 이 레포에는 테스트 명령이 따로 없다).
2. 아키텍처 체크리스트 대조: `docs/plans/tab-2026-12-22/ARCHITECTURE.md`의 「경계·의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 `phases/tab-frame/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 훅 전부 · `dotfiles/sync.sh` · `dotfiles/claude/**`를 고치지 않는다(R-12). 지휘 폴더의 실제 장부 · 원장을 읽지도 쓰지도 않는다. 확인은 임시 폴더의 지어낸 자료로만 한다.
- 이 레포는 공개돼 있다. 코드 주석 · 예시 · 커밋 글에 사람 이름 · 개인 컴퓨터의 실제 경로 · 실제 부탁 글을 쓰지 않는다. 예시는 지어낸다(예: 「쿠폰 만료 문구 고치기」).
- 이 step에 없는 탭(실수노트 · 사용량)과 위 상태판의 모양은 만들거나 바꾸지 않는다. 다음 PR이 한다.

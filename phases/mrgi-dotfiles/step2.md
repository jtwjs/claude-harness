# Step 2: sync-checkout

## 읽어야 할 파일

- docs/mrg-2026-12-18/ADR.md 결정 2 · 3, DESIGN-DOC.md 「`dotfiles/sync.sh` 앞머리 확인 순서」 · 「`machine.json` 꼴」 · 「읽는 함수 paths.py」, INVENTORY.md B6 · B8
- `dotfiles/sync.sh`, `plugins/claude-harness/hooks/lib/paths.py`(CLI `machine <키>` · `private-list`), `dotfiles/tests/test_sync_*.py`

## 의도

- `dotfiles/sync.sh`는 받기 전용 clone(이 맥 `machine.json`의 `syncCheckout`)에서만 돈다. 개발 checkout · main 아닌 브랜치 · 안 올린 변경 위에서 pull 하지 않는다(B6, AC-5 · 6 · 7)
- 비공개 목록 경로를 계약에서 읽는다(B8). `cleanupPeriodDays`를 레포에 넣는 키로(사용자 결정)

## 작업

0. 먼저 이름 바꾸기(사용자 결정 2026-12-19: 폴더 `home/` → `dotfiles/`). 이 커밋만 따로 한다
   - `git mv home dotfiles` · `git mv .claude/rules/home-non-obvious-patterns.md .claude/rules/dotfiles-non-obvious-patterns.md` · `git mv .claude/rules/home-testing.md .claude/rules/dotfiles-testing.md`
   - 두 규칙 파일의 `paths:` · 본문의 `home/` → `dotfiles/`(testing 69줄 구현 패턴 경로 포함) · `dotfiles/CLAUDE.md` 검증 칸의 `home/tests` → `dotfiles/tests`
   - step 1에서 남긴 것도 같이 고친다: `dotfiles/CLAUDE.md` 끝 「규칙 · 참고」가 지운 `.claude/README.md` 등을 가리키면 새 자리(루트 `.claude/rules/dotfiles-*.md` · `dotfiles/docs/…`)로. `dotfiles-non-obvious-patterns.md`의 파일 자리 표시가 옛 레포 기준(`sync.sh` · `herdr/seat/…`)이면 `dotfiles/sync.sh` 꼴로, seat 자리는 「harness-studio `seat/seat.py`」로. 규칙 낱말 뜻은 바꾸지 않는다
   - 규칙 파일이다. 사용자 확인을 받고 커밋한다
   - `bash scripts/syntax-check.sh` 종료 0
1. 앞머리(잠금을 잡기 전, 인자 읽은 뒤): 설계서 확인 순서 1 ~ 4 그대로
   - `TOP="$(git -C "$REPO" rev-parse --show-toplevel)"`, `PATHS="$TOP/plugins/claude-harness/hooks/lib/paths.py"`. `PATHS`가 없으면 「하네스 레포의 dotfiles/sync.sh로만 돈다」 종료 1
   - `SC="$(python3 "$PATHS" machine syncCheckout)"`. 비었고 `--first`면 `machine.json`을 만든다: 자리는 `paths.json` `local.dir`/`local.machine`(`python3 "$PATHS" get local.dir`로 읽고 `~`를 편다), 꼴 `{"version": 1, "syncCheckout": "<TOP, 홈 아래면 ~/…>", "vault": ""}`. 만든 경로를 한 줄 알린다
   - 비었고 `--first`가 아니면 「이 맥에 받기 clone이 정해지지 않았다. 받기 clone에서 `dotfiles/sync.sh --first`」 종료 1
   - `SC`와 `TOP`(실제 경로 비교, `cd … && pwd -P`)이 다르면 「받기 clone은 <SC>」 종료 1(AC-6)
   - 브랜치가 main이 아니면 종료 1(AC-5). `git -C "$TOP" status --porcelain`이 비지 않으면 종료 1(AC-7, `dotfiles/` 밖 변경도 막는다). 둘 다 export 전이다. 단 `--first`는 export를 안 하니 이 둘만 본다
2. 4단계 pull: `git -C "$TOP" pull --rebase --ff-only --quiet`(레포 = TOP). 다른 git 명령도 레포 자리가 `REPO`(= dotfiles/)로 남아 있으면 `TOP`인지 본다 — `dotfiles/` 아래 경로를 다루는 곳(export 복사 · 변경 검사 `git status -- .`)은 `REPO` 그대로
3. 비밀값 검사(217줄 꼴): `co="$(python3 "$PATHS" private-list)"`. 출력이 비면 지금처럼 「없어 회사 식별자 검사만 건너뜀」 · `co=/dev/null`
4. settings 허용 목록 `KEEP`에 `"cleanupPeriodDays"`를 더한다
5. `dotfiles/tests/test_sync_*.py`: 가짜 레포가 위 앞머리를 지나도록 고친다 — 가짜 레포에 `plugins/claude-harness/hooks/lib/paths.py` · `plugins/claude-harness/paths.json`을 복사하고, `sync.sh`를 가짜 레포 `dotfiles/sync.sh` 자리에 두고, 가짜 HOME에 `machine.json`(syncCheckout = 가짜 레포)을 쓴다. 기대값은 바꾸지 않는다. 새 테스트 파일 · 새 케이스는 만들지 않는다(ADR-072). 고친 케이스 수를 보고한다
6. `bash -n dotfiles/sync.sh` 종료 0 · 루트 `bash scripts/syntax-check.sh` 종료 0

## 금지

- 테스트를 돌리지 않는다(검증 세션이 사본에서 돌린다)
- launchd · 상태줄 · daily-hub는 다음 step

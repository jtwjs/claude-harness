# Step 5: switch-doc

## 읽어야 할 파일

- DESIGN-DOC.md 「12. 배포와 롤백」, INVENTORY.md B11 · B12, `dotfiles/README.md`, 루트 `README.md` 「세 레포의 관계」 · `CLAUDE.md:8`

## 의도

- 맥 전환 절차를 `dotfiles/README.md` 한 절로 둔다. 사람이 맥마다 따라 한다(트랙은 실행하지 않는다). 머지 전에 사용자가 본다(지휘 결정)
- 넘겨받은 리뷰 🟢 하나를 루트 `CLAUDE.md:8`에 넣는다

## 작업

1. `dotfiles/README.md` 「맥 전환(옛 dotfiles → 하네스 dotfiles/)」 절. 번호 명령문, 각 단계 끝에 「확인: …」 한 줄. 되돌리는 법 한 절
   1. 받기 전용 clone: `git clone https://github.com/jtwjs/claude-harness <받기 clone 자리>` (개발 checkout과 다른 폴더. 자리는 사람이 고른다)
   2. 옛 잡 내리기: `launchctl bootout gui/$(id -u)/local.claude-dotfiles.sync` — 확인: `launchctl list | grep claude-dotfiles` 0줄
   3. 비공개 목록 옮기기: `~/.config/claude-dotfiles/company-patterns` → `~/.config/claude-harness/company-patterns`(복사, 옛 파일은 PR-5 전까지 둠)
   4. 첫 받기: `<받기 clone>/dotfiles/sync.sh --first` — `machine.json`을 만들고 레포 → 이 맥으로 받는다(export 없음. 이 맥 `~/.claude`의 사람 이름 글이 레포의 「사용자」 글로 바뀐다 — step 4)
   5. 새 잡 올리기: plist의 `__REPO__`를 받기 clone 자리로 바꿔 `~/Library/LaunchAgents/`에 두고 `launchctl bootstrap gui/$(id -u) <plist>` — 확인: `launchctl list | grep claude-harness.dotfiles-sync`
   6. 마켓플레이스 · 전역 설정: 바꿀 것이 없으면 「없음」이라고 적는다(마켓플레이스는 이미 jtwjs/claude-harness). 지휘 · 점검 레포 목록(`~/.claude/conductor.json` `repos` 등, B12)에서 claude-dotfiles · stack-kits 빼기는 사람 몫으로 한 줄
   7. seat: harness-studio `./install.sh`로 새 seat.py를 깐다(탭 줄 글자가 「내 차례」로 바뀐다)
   - 되돌리기: 새 잡 bootout → 옛 plist bootstrap. 옛 dotfiles clone · plist는 PR-5 전까지 지우지 않는다
2. `dotfiles/README.md` 첫머리: 「이 폴더는 2026-12 claude-dotfiles(a6a8e56)에서 옮겨 왔다. 옛 레포는 보관 예정」 두 줄
3. 루트 `CLAUDE.md:8`: 「마지막 kit 실행(`gh run list --workflow kits.yml --branch <브랜치> -L 1`)의 `headSha`가」 → 「마지막 kit 실행(`gh run list --workflow kits.yml --branch <브랜치> -L 1 --json headSha,conclusion`)이 `success`이고 그 `headSha`가」. 나머지 글자 그대로. 규칙 파일 — 사용자 확인을 받고 커밋한다
4. 루트 `bash scripts/syntax-check.sh` 종료 0

## 금지

- 이 맥에서 절차를 실행하지 않는다(launchctl · clone · ~/.config 쓰기 모두 사람)
- 문서에 홈 절대 경로 · 사람 이름을 쓰지 않는다(`~` 꼴 · 「<받기 clone 자리>」)

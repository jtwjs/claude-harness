# Step 3: launchd

## 읽어야 할 파일

- docs/mrg-2026-12-18/ADR.md 결정 2, INVENTORY.md B11, `dotfiles/launchd/sync-auto.sh` · `dotfiles/launchd/local.claude-dotfiles.sync.plist`, `dotfiles/README.md` 「자동 받기」

## 의도

- 자동 받기가 하네스 레포 받기 clone에서 `dotfiles/launchd/sync-auto.sh`를 부른다. 라벨 `local.claude-harness.dotfiles-sync`(B11). 옛 잡과 같은 `~/.claude`에 쓰지 않도록 이름이 다르다

## 작업

1. plist: `git mv dotfiles/launchd/local.claude-dotfiles.sync.plist dotfiles/launchd/local.claude-harness.dotfiles-sync.plist`. `Label` → `local.claude-harness.dotfiles-sync`. 스크립트 자리표시 `__REPO__/launchd/sync-auto.sh` → `__REPO__/dotfiles/launchd/sync-auto.sh`(`__REPO__`는 받기 clone 최상위). 다른 키는 그대로
2. `sync-auto.sh`: `REPO`를 받기 clone 최상위로(`git -C "$(dirname "$0")" rev-parse --show-toplevel`), 부르는 것은 `"$REPO/dotfiles/sync.sh" --yes`. 머리 주석 「dotfiles main」 → 「하네스 레포 main」, 알림 제목 「dotfiles 자동 받기」 → 「dotfiles 자동 받기」, 기록 파일 이름 `claude-dotfiles-sync.*` → `claude-harness-dotfiles-sync.*`
3. `dotfiles/README.md` 「자동 받기」 설치 글: 새 plist 이름 · 라벨 · `__REPO__`가 받기 clone 최상위라는 것. 옛 잡 내리기는 step 5 맥 전환 문서로 넘긴다(여기서는 「맥 전환 문서를 본다」 한 줄)
4. `bash -n dotfiles/launchd/sync-auto.sh` · `plutil -lint dotfiles/launchd/local.claude-harness.dotfiles-sync.plist` 종료 0

## 금지

- 이 맥의 `~/Library/LaunchAgents`를 건드리지 않는다(맥 전환은 사람)
- 테스트를 돌리지 않는다

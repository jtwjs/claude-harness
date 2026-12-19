# Step 3: switch-guide

## 읽어야 할 파일

- `dotfiles/README.md` 전체(특히 「빠른 시작」 · 「자동 받기」 · 「맥 전환(옛 dotfiles → 하네스 dotfiles/)」 · 「되돌리기」)

## 의도

- 옛 레포로 받던 맥이 더는 없다(사용자 2026-12-19). 옛 잡 · 옛 clone · 옛 비공개 폴더도 치웠다. 그래서 「맥 전환」 절과 「되돌리기」 절은 쓸 데가 없다(되돌리기가 부르는 옛 plist가 없다)
- 다만 그 절에는 새 맥에도 필요한 순서(받기 전용 clone · 비공개 목록 자리 · `--first` · 새 plist)가 섞여 있다. 이것이 「빠른 시작」 · 「자동 받기」에 없으면 그쪽으로 옮긴 뒤 지운다

## 작업

1. 「빠른 시작」 · 「자동 받기」를 읽고, 새 맥 순서 넷이 있는지 본다: ① 받기 전용 clone을 따로 만든다(개발 checkout과 다른 폴더) ② 비공개 목록은 `~/.config/claude-harness/company-patterns` ③ 첫 받기는 그 clone에서 `dotfiles/sync.sh --first` ④ 자동 받기 plist의 `__REPO__`를 받기 clone 자리로 바꿔 올린다(라벨 `local.claude-harness.dotfiles-sync`)
2. 빠진 것만 「빠른 시작」(①②③) · 「자동 받기」(④)에 한 줄씩 더한다. 「맥 전환」 절의 명령 글자를 그대로 옮긴다
3. 「맥 전환(…)」 절과 「되돌리기」 절을 지우고, 그 자리에 한 줄: 「옛 claude-dotfiles 레포로 받던 맥의 전환 절차는 이 폴더를 들인 PR(#260)에 있다」
4. 머리 인용 「옛 레포는 보관 예정이다. 옛 레포로 받던 맥은 아래 「맥 전환」을 따른다.」 → 「옛 히스토리는 claude-dotfiles 레포에 있다.」 · 「자동 받기」 안 「옛 잡(`local.claude-dotfiles.sync`)이 깔린 맥은 … 「맥 전환」을 본다」 줄을 지운다
5. 다른 줄은 건드리지 않는다

## 확인

- `grep -n "맥 전환\|되돌리기\|local.claude-dotfiles\|\.config/claude-dotfiles" dotfiles/README.md` → 3의 한 줄만
- 「빠른 시작」 · 「자동 받기」에 ①~④가 다 있다(검증 세션이 읽어 본다)
- `bash scripts/syntax-check.sh` 종료 0

## 커밋

- `docs: dotfiles README 맥 전환 · 되돌리기 절을 걷고 새 맥 순서만 남긴다 (mrgi-copies step 3, ADR-071)`
- push 하지 않는다

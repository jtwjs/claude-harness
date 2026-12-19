## 2026-12-19 — mrgi-dotfiles (세 레포 합치기 PR-4, dotfiles 들이기)

- 숫자: step 5 · 완료 5 · 되돌려 보냄 0 · 판정 실패 0. 구현 세션 커밋 9(덧 둘 포함)를 push 전에 내용별로 다시 접었다(아래 막힌 지점 3). 리뷰는 검증 세션 확인과 `sdd-review` 체크리스트만(ADR-072)
- 결과(사본 · 임시 HOME에서 돌림):

  | 잰 것 | 결과 |
  |---|---|
  | `dotfiles/tests` sync 테스트 | 67개 OK |
  | 문법 검사 | 파일 177개 · 실패 0 |
  | `dotfiles/sync.sh` 앞머리 | machine.json 없음 · 다른 checkout · main 아님 · 안 올린 변경 → 모두 종료 1 |
  | 첫 받기 `--first --yes` | 종료 0, `machine.json` 생김, `~/.claude`에 깔림 |
  | dotfiles 본문 사람 이름 | 말투 파일 이름 글자만 남음 |

- 막힌 지점:
  - 구현 도중 폴더 이름이 `home/` → `dotfiles/`로 바뀌었다(사용자 결정). 구현 세션을 커밋 자리에서 멈추고 phase 글을 먼저 고친 뒤 `git mv` 커밋 하나로 옮겼다. 같은 worktree라 두 세션이 동시에 커밋하지 않도록 차례를 주고받았다
  - 이름 바꾸기가 레포 밖으로 번졌다. `dotfiles/claude/`는 이 맥 `~/.claude`의 사본이라, 바꾼 글이 맥 전환 뒤 전역 지침 · 말투 글에 깔린다. 사용자에게 물어 「바꾼다」(A)를 받았고, 첫 받기를 `--first`(export 없음)로 해 옛 글과 부딪치지 않게 했다
  - 들인 첫 커밋에 사람 이름이 있었다(바꾸기는 step 4). 브랜치를 push하면 앞 커밋에 남아서, step 5까지 로컬에서만 커밋하고 끝에 출발점으로 soft reset해 이름 없는 트리로 다시 커밋했다
  - `cleanupPeriodDays`를 받는 키 목록에만 넣고 레포 값은 없었다. 맥 전환이 export 없는 `--first`라 다른 맥이 90을 못 받는다 — 임시 HOME 첫 받기 뒤 settings를 보다 찾았다
- 잘 된 것: 구현 세션이 `--first`가 `machine.json`을 먼저 쓰면 개발 checkout이 받기 clone으로 남는 틈을 짚어 순서를 바꿨다. 판정을 사본 · 임시 HOME에서 돌려 이 맥 설정과 다른 폴더를 건드리지 않았다
- 원인 축: 설계(이름 바꾸기가 이 맥 사본으로 번지는 것 · 레포 기본값과 받는 키 목록의 차이를 보지 않았다)
- 남긴 자산: `dotfiles/README.md` 맥 전환 절차 · 되돌리는 법. 테스트는 더하지 않았다(ADR-072)
- REFLECT 건너뜀: 적중 판정 · 게이트 보정 — 대상 없음(원장 `pending-hits` · `pending-gates` 출력 0줄)
- REFLECT 건너뜀: 더하기만 금지의 지울 후보 — 옮긴 규칙 둘 말고 규칙 · 스킬을 더하지 않았다

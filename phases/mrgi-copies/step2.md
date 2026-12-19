# Step 2: legacy-read

## 읽어야 할 파일

- docs/mrg-2026-12-18/ADR.md 결정 2 · 8, INVENTORY.md B8
- `plugins/claude-harness/paths.json`, `plugins/claude-harness/hooks/lib/paths.py`(머리 설명 · `LOCAL_KEYS` · `private_list`), `plugins/claude-harness/hooks/lib/identifier_check.py` 89줄 설명, 루트 `README.md` 98줄(`identifier-check` 줄), `docs/changes/0.87.0.md`(꼴)

## 의도

- 옛 비공개 폴더(`~/.config/claude-dotfiles`)를 읽는 대체 길을 걷는다. 옛 레포를 쓰는 맥이 없고(사용자 2026-12-19) 이 맥의 옛 폴더도 치웠다. 남겨 두면 아무도 안 쓰는 길이 계약과 훅 설명에 남는다
- 새 자리에 목록이 없으면 지금 「목록 없음」과 같게 된다(대체 길이 없을 뿐, 막는 규칙은 그대로)

## 작업

1. `plugins/claude-harness/paths.json`: `local.legacyDir` 줄을 지운다(앞 줄 끝 쉼표 정리)
2. `plugins/claude-harness/hooks/lib/paths.py`
   - `LOCAL_KEYS`에서 `"legacyDir"`를 뺀다
   - `private_list()`: `old_t`와 옛 자리 분기 · stderr 안내를 지운다. 새 자리 파일이 있으면 그 경로, 없으면 `None`. 설명 줄 「새 자리 → 옛 자리(stderr 안내) → None」 → 「새 자리 → None」
   - 머리 설명의 「local.legacyDir 는 없어도 된다.」 문장을 지운다
3. `identifier_check.py` 89줄 설명: 「옛 자리 … 안내를 붙인다.」 문장을 지운다. 코드에 옛 자리 안내를 붙이는 줄이 따로 있으면 같이 지운다(`grep -n "옛 자리\|옮기" identifier_check.py`로 본다)
4. 루트 `README.md` 98줄: 옛 폴더를 말하는 구절만 지운다
5. 버전 0.87.1
   - `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json`의 플러그인 버전 `0.87.0` → `0.87.1`
   - `docs/changes/0.87.1.md`(0.87.0 꼴): 「비공개 목록: 옛 자리 `~/.config/claude-dotfiles/company-patterns` 대체 읽기를 걷었다. 목록은 `~/.config/claude-harness/company-patterns`에서만 읽는다(하네스 레포 ADR-071)」 · 「업그레이드 영향: 옛 자리에만 목록이 있는 맥은 목록 검사가 빠진다 — `~/.config/claude-harness/`로 옮긴다」
6. 다른 줄은 건드리지 않는다

## 확인

- `grep -rn "legacyDir\|claude-dotfiles" plugins README.md` → 0줄(docs/changes 옛 판 기록은 세지 않는다)
- 임시 HOME 둘로 `python3 plugins/claude-harness/hooks/lib/paths.py private-list`: 새 자리에 파일 있음 → 그 경로 · 종료 0 / 옛 자리에만 있음 → 출력 없음 · 종료 0
- `bash scripts/syntax-check.sh` 종료 0
- `python3 -c "import json;json.load(open('plugins/claude-harness/paths.json'))"` 종료 0

## 커밋

- `refactor: 비공개 목록 옛 자리 대체 읽기를 걷는다 (0.87.1, mrgi-copies step 2, ADR-071)`
- push 하지 않는다

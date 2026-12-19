# Step 4: anchors-names

## 읽어야 할 파일

- INVENTORY.md X1 · C6 · B13, DESIGN-DOC.md 「읽는 쪽」 표(상태줄 · daily-hub 줄), 결정 표 6(home 사람 이름)
- `dotfiles/claude/statusline-sdd.py:13-15` · `dotfiles/claude/bin/daily-hub:8` · `.claude-plugin/marketplace.json`

## 의도

- 상태줄 트랙 요약(X1)과 daily-hub(C6)가 하네스가 어디 깔렸는지를 `machine.json` `syncCheckout` 한 곳에서 찾는다. 지금 상태줄은 옮겨 간 옛 자리를 봐서 트랙 줄이 안 나온다
- dotfiles 본문의 사람 이름을 「사용자」로(결정 표 6). 말투 파일 이름과 그 이름을 부르는 키는 그대로

## 작업

1. `statusline-sdd.py`: `HARNESS` 결정 순서 — `CLAUDE_HARNESS_ROOT`가 있으면 그것. 없으면 `~/.config/claude-harness/machine.json`의 `syncCheckout`(`~` 폄)을 읽고 그 clone의 `.claude-plugin/marketplace.json`에서 `name == "claude-harness"`인 플러그인의 `source`(예 `./plugins/claude-harness`)를 붙인다. 파일 · 키가 없거나 깨졌으면 트랙 줄만 건너뛴다(지금처럼 빈 줄, 예외를 내지 않는다). `TRACKS` · `CONDUCTOR`는 그 아래 `skills/conductor/scripts/tracks_status.py` · `hooks/lib/conductor.py`. 표준 라이브러리만
2. `daily-hub`: `PY` = `<syncCheckout>/scripts/daily-hub/daily_hub.py`(개발 쪽 스크립트라 clone 최상위 기준). `machine.json`을 못 읽으면 지금 꼴 그대로 「없음」 알림 + 종료 1. 읽기는 `python3 -c` 한 줄(json)
3. 사람 이름 → 「사용자」: 말투 파일 이름 · 키(말투 파일 이름 글자, `outputStyle` 값, 파일 이름)를 뺀 본문의 이름 낱말만. 이름 글자는 이 글에 적지 않는다 — 말투 파일 이름의 앞 마디가 그 이름이다. 자리(검증 세션이 a6a8e56에서 셈): `claude/CLAUDE.md:41` · `claude/output-styles/` 말투 파일 본문(3 · 11 · 23 · 35 · 53 · 60 · 61 · 64 · 75 · 79 · 96 · 109줄) · `herdr/config.toml:24`. 뜻이 바뀌는 문장은 만들지 않는다 — 낱말만 바꾸고 조사만 맞춘다(「<이름> 차례」 → 「사용자 차례」, 「<이름>이」 → 「사용자가」)
4. 끝나면 `dotfiles/` 안 이름 낱말 grep(대소문자 무시)이 말투 파일 이름 글자 줄만 남는다
5. 루트 `bash scripts/syntax-check.sh` 종료 0

## ⚠️ 알아 둘 것

- `dotfiles/claude/`는 이 맥 `~/.claude`의 사본이다. 이 step의 이름 바꾸기는 맥 전환 뒤 받기(import)가 `~/.claude/CLAUDE.md` · `~/.claude/output-styles/` 말투 파일에 그대로 깐다. 반대로 전환 전 이 맥 `~/.claude`에는 이름이 남아 있어 첫 export가 레포와 다르다고 멈춘다 → 맥 전환 문서(step 5)는 첫 받기를 `--first`(export 없음)로 한다

## 금지

- 이 맥 `~/.claude` · `~/.config`를 건드리지 않는다
- 테스트를 돌리지 않는다

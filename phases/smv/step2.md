# Step 2: install-list

## 읽어야 할 파일

- CLAUDE.md, docs/smv-2026-12-19/{PRD,ARCHITECTURE,ADR}.md
- `dotfiles/sync.sh:88-95` · `dotfiles/README.md` · `dotfiles/docs/glossary.md`
- `docs/smv-2026-12-19/DESIGN-DOC.md` 「10. 상세 설계」(규칙 diff · 진행판 표)

## 의도

- 채우는 수용 조건: AC-2 · AC-5. 동기화 하나로 상태판이 깔리고, 지금 쓰는 글이 새 자리를 가리킨다
- `tdd: false` 사유: ADR-072(이 레포는 테스트를 두지 않는다)

## 작업

1. `dotfiles/sync.sh`: `CONFIG_FILES`에 `herdr/seat/seat.py`를 더한다. 위 주석의 「지휘 자리 스크립트(seat.py)는 harness-studio `install.sh`가 깐다」를 빼고 상태판도 이 목록으로 깐다고 적는다. 다른 줄은 고치지 않는다.
2. `dotfiles/README.md`
   - 42줄 표: 레포 위치를 `herdr/seat/seat.py`로
   - 57줄 「지휘 자리를 쓰면 → harness-studio clone …」을 지운다
   - 76줄: 「`seat.py`는 harness-studio 레포가 정본이고 …」를 빼고, 상태판도 레포가 정본이라고 잇는다
   - 「상태판」 절을 「셸 alias」 앞에 더한다. 담을 것: 고친 뒤 볼 것(`bash scripts/syntax-check.sh` · herdr를 업데이트하면 `herdr/seat/HERDR-CHECK.md`를 한 번 돈다) · 머지하면 자동 받기가 묻지 않고 깔고 떠 있는 상태판은 다시 띄워야 바뀐다 · 동기화 목록(`CONFIG_FILES`)을 바꾼 PR은 머지 뒤 `sync.sh`를 한 번 더 돌려야 깔린다 · 설계서의 진행판 표 쓰는 법 표
3. `dotfiles/docs/glossary.md:10`: `harness-studio 레포 `seat/seat.py`` → `` `dotfiles/herdr/seat/seat.py` ``
4. `.claude/rules/dotfiles-non-obvious-patterns.md` 40 · 41줄: 설계서의 diff 그대로. 사용자가 승인했다. 이 두 줄 말고는 규칙 파일을 고치지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git grep -n harness-studio -- . ':!docs' ':!phases'`가 0줄
- 검증 세션이 `python3 -m unittest discover -s dotfiles/tests -p 'test_*.py'`를 돌린다(고치기 전 67개 통과)

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`까지만 돌린다.
2. `docs/smv-2026-12-19/ARCHITECTURE.md`의 경계 · 불변 규칙과 대조한다.
3. 결과는 검증 세션이 `phases/smv/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`dotfiles/tests/`) 수정 금지.
- 이 작업 폴더 밖에 쓰지 않는다. harness-studio 폴더는 읽기만 한다. `dotfiles/sync.sh`를 실행하지 않는다.
- `~/.claude` 아래(대화 기록 · 설정)를 읽지 않는다.
- 사람 이름 · 홈 절대 경로를 쓰지 않는다.

# Step 1: card-skip-repos

## 읽어야 할 파일

- CLAUDE.md, docs/hfp-2026-12-18/{PRD,ARCHITECTURE,ADR}.md (ADR-069 결정 5가 이 step의 계약)
- docs/hfp-2026-12-18/DESIGN-DOC.md 「8. 상황별 동작」 카드 줄 · 「10. 상세 설계」 카드 보내기 · 글 절
- `plugins/claude-harness/scripts/catalog_card.py` 전체(특히 `_find_card` · `REQUIRED_KEYS` · `to` · `main` · 머리 docstring의 Usage · Exit)
- `plugins/claude-harness/docs/learning-level.md` 「보내기」 절(110행 근처)
- `plugins/claude-harness/skills/conductor/references/seat.md` 7-12행(지휘 설정 꼴 · `secondBrain` 칸 뜻)
- 이 step 테스트: `hooks/tests/catalog-card.sh`의 「설정 칸 읽기(to)」 절(검증 세션이 고쳐 커밋한다. 기존 `cc-to-reads-setting` · `cc-to-no-setting`은 `to <카드>`로 바뀐다)

## 의도

- 채우는 수용 조건: AC-9 · AC-10 · AC-11 · AC-12 — 지휘 설정의 모으지 않는 레포 목록에 든 레포 카드는 보내지 않고 「카드 저장소로 못 보냄: 모으지 않는 레포」를 단다

## 작업

- `plugins/claude-harness/scripts/catalog_card.py`
  - 사용법: `to <파일|->`(`-`면 stdin). `main`은 `argv`가 `["to", <값>]`일 때 `to(<값>)`을 부른다. 인자 없는 `to`는 종료 2(사용법). docstring Usage · Exit 줄도 맞춘다
  - `to(src)` 순서
    1. 카드 글을 읽는다(못 읽으면 종료 2 「파일을 못 읽음」). `_find_card`로 카드를 찾는다(없으면 종료 2 「카드 없음: 첫 줄이 「열쇠 」인 코드 블록이 없다」, `check`와 같은 문구)
    2. 열쇠 줄에서 `repo=` 값을 읽는다. 없으면 종료 1 「카드에 repo 열쇠가 없음」
    3. 지금처럼 설정을 읽고 `secondBrain.session`을 검사한다(지금 문구 · 종료 코드 그대로)
    4. `secondBrain.skipRepos`: 칸이 없으면 거르지 않는다. 값이 `list`가 아니거나, 항목 하나라도 `str`이 아니거나 `REQUIRED_KEYS["repo"]` 정규식(owner/name)에 안 맞으면 종료 1 「secondBrain.skipRepos 꼴이 틀림」. 카드 `repo`의 소문자와 항목 소문자(앞뒤 공백 뗌)가 같은 것이 있으면 종료 1 「모으지 않는 레포」
    5. 세션 이름 한 줄을 stdout에 내고 종료 0
  - stderr는 지금처럼 `_die`의 `catalog_card: <이유>` 한 줄이다. 이유에 레포 이름 · 경로를 넣지 않는다
  - 읽기만 한다. 파일을 쓰지 않고 네트워크 · git을 부르지 않는다(지금 규칙)
- `plugins/claude-harness/docs/learning-level.md` 「보내기」 2: `python3 "$(claude-harness root)/scripts/catalog_card.py" to <파일>`(1에서 검사한 그 파일)로 받는 세션 이름을 읽는다. 지휘 설정 칸 `secondBrain.session`과 `secondBrain.skipRepos`를 같이 적는다. 종료 1 · 2면 보내지 않고 「카드 저장소로 못 보냄: <이유>」를 단다. 모으지 않는 레포면 그 줄은 「카드 저장소로 못 보냄: 모으지 않는 레포」다
- `plugins/claude-harness/skills/conductor/references/seat.md`
  - 7행 설정 꼴의 `secondBrain` 객체에 `"skipRepos": ["<owner/name>"…]`을 더한다
  - 12행 뒤에 뜻 줄 하나: `secondBrain.skipRepos`는 지식 저장소가 학습 재료를 모으지 않는 레포 목록(`owner/name`)이다. 카드를 만드는 세션이 `catalog_card.py to <카드 파일>`로 읽고, 카드 `repo`가 목록에 있으면 보내지 않고 「카드 저장소로 못 보냄: 모으지 않는 레포」를 단다. 없거나 비면 다 보낸다. 값은 지휘가 넣는다
- `seat.md` 11행의 `catalog_card.py to`는 `catalog_card.py to <카드 파일>`로 맞춘다
- 고친 뒤 `grep -rn 'catalog_card.py" to\b\|catalog_card.py to\b' plugins/`로 인자 없는 `to`가 남은 글이 없는지 본다(있으면 같이 고친다. 쌓기만 하는 기록 `docs/` 날짜 폴더 · `phases/`는 빼고)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `cc-to-skip-empty-sends`(`skipRepos` 없음 · `[]` · 다른 레포만 → 종료 0 · 세션 이름)
  - 비정상 입력: `cc-to-skip-bad-shape`(`"acme/dotfiles"` 문자열 · `[1]` · `["dotfiles"]` → 종료 1 · 「secondBrain.skipRepos 꼴이 틀림」 · stdout 빔)
  - 실패 경로: `cc-to-skip-listed`(`["acme/dotfiles"]` · 카드 `repo=Acme/Dotfiles` → 종료 1 · 「모으지 않는 레포」 · stdout 빔) · `cc-to-needs-card`(인자 없는 `to` · 카드 없는 파일 → 종료 2)
  - 상태 전이: `cc-doc-send-uses-card`(`learning-level.md` 보내기 2에 `to <파일>`과 「모으지 않는 레포」, `seat.md`에 `skipRepos`)
  - 동시성: 해당 없음: 스크립트는 읽기만 한다
- 바뀐 기존 케이스 `cc-to-reads-setting` · `cc-to-no-setting`(카드를 넘긴 꼴) 통과

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/hfp-2026-12-18/ARCHITECTURE.md` 경계(`catalog_card.py`는 `hooks/lib/`를 불러오지 않는다 · 이유 글에 레포 이름 없음).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/hfp-card/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 실제 `~/.claude/conductor.json`을 읽거나 고치지 않는다.
- `check` · `names`의 동작을 바꾸지 않는다.

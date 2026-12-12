# Step 1: learn-shot-image-kind

## 읽어야 할 파일

- CLAUDE.md, docs/elf-2026-12-12/{PRD,ARCHITECTURE}.md
- docs/elf-2026-12-12/DESIGN-DOC.md 「맥락」의 렌더 🟢 조사 · 「4. 고른 안과 버린 안」 image-kind · 「8. 상황별 동작」
- plugins/claude-harness/skills/explain/scripts/learn_shot.py (전부, 특히 1-20 독스트링 · 233-268 결과 판정과 쓰기)
- hooks/tests/explain-learn-shot.sh (케이스 여섯, 읽기만)

## 의도

- 채우는 수용 조건: AC-1(깨진 그림 → 종료 3 · 그림 0개) · AC-2(이름 끝 = 내용 형식 · 머리 · 끝 온전)
- 검증 세션이 확인한 것(그대로 따른다): Aside는 `page.screenshot()` · `{ type: 'png' }` · `{ type: 'jpeg' }` 모두 같은 JPEG(앞 `ffd8ffe0` · 끝 `ffd9`)를 준다. 형식을 고를 수 없다. Read 도구는 `.png` 이름의 JPEG도 읽지만, 이름과 내용이 다르면 다른 도구가 잘못 읽는다

## 작업

- `learn_shot.py`
  - 모듈 상수 둘을 더한다: PNG 머리 `b"\x89PNG\r\n\x1a\n"` · JPEG 머리 `b"\xff\xd8\xff"`
  - 함수 `image_kind(data: bytes) -> str | None`를 더한다: PNG 머리로 시작하고 `data[-8:-4] == b"IEND"`면 `"png"`, JPEG 머리로 시작하고 `data[-2:] == b"\xff\xd9"`면 `"jpg"`, 아니면 `None`
  - 지금 258-265줄(그림마다 풀고 바로 쓰기)을 두 바퀴로 나눈다
    1. 모든 그림을 먼저 푼다. `base64.b64decode(..., validate=True)`가 `ValueError`면 지금처럼 `cannot(f"Aside 실패 · 그림 {fid} 그림 글이 깨짐")`. 푼 바이트의 `image_kind`가 `None`이면 `cannot(f"Aside 실패 · 그림 {fid} 깨짐")`. 이 바퀴에서는 파일을 쓰지 않는다
    2. 모두 통과한 뒤에만 `<임시 폴더>/<NN>-<그림 id 또는 analogy>.<kind>`로 쓰고 절대 경로를 한 줄씩 stdout · 종료 0
  - 독스트링 · 주석의 「PNG」를 렌더 결과를 가리키는 자리에서 「그림」으로 바꾼다(1-20줄). 「Aside는 type png 에도 JPEG를 준다. 이름 끝은 실제 형식(.png · .jpg)이다」 한 줄과, 종료 3 갈래에 「그림이 깨짐」을 더한다. REPL 쪽 표지 `ANLPNG`와 `page.screenshot({ type: 'png' })`는 그대로 둔다(계약 이름)
- 그 밖의 파일은 바꾸지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck` · `verify.build`: 비어 있다. `python3 -m py_compile plugins/claude-harness/skills/explain/scripts/learn_shot.py`는 구현 세션도 돌려도 된다
- `verify.$step.test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다. 이 컴퓨터는 Aside가 연결돼 있어 실제 렌더 케이스가 돈다(건너뜀이면 판정 재료로 쓰지 않는다)
- 엣지 5축:
  - 빈 값·경계: `learn_shot_long_figure_not_cut`(그림 높이를 형식대로 읽는다. 창 높이 1000 고정 변이는 이 케이스가 잡는지 검증 세션이 판정 때 한 번 돌린다)
  - 비정상 입력: `learn_shot_broken_image_exit3`(가짜 Aside가 셋 중 둘째만 끝이 잘린 JPEG)
  - 실패 경로: `learn_shot_no_aside_exit3` · `learn_shot_aside_fails_exit3`(그림 수를 .png · .jpg 둘 다 센다)
  - 상태 전이: `learn_shot_renders_png_per_analogy`(정상 흐름 · 이름 끝 = 내용 형식)
  - 동시성: 해당 없음: Aside 호출 한 번 안에서 그림을 차례로 찍는다
- 검증 세션이 테스트 커밋에서 고친 것: `hooks/tests/explain-learn-shot.sh`(그림 수 · 높이 · 형식 도우미, 정상 케이스 형식 확인, 새 케이스 하나)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다. 스크립트를 손으로 한 번 돌려 보는 것도 된다(사용자 Aside에 창이 잠깐 열린다).
2. 아키텍처 체크리스트 대조 — `docs/elf-2026-12-12/ARCHITECTURE.md` 「불변 규칙」(종료 코드 뜻 · 표준 파이썬만 · 임시 폴더 하나 · 입력 그대로).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/elf/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 플러그인 글에 하네스 ADR 번호를 쓰면 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 본다).
- Aside 설정(`aside settings` · 로컬 파일 접근 · 계정)을 바꾸지 않는다. 다른 프로세스를 이름으로 죽이지 않는다(`pkill -f` 금지). `rm -rf`는 훅이 막는다. 임시 폴더는 실행마다 새 이름으로 만든다.
- 커밋은 `learn_shot.py` 한 파일만 경로를 지정해 올린다(`git commit -am` 금지). 작업 폴더의 `phases/` · `docs/` 변경은 검증 세션 몫이다.

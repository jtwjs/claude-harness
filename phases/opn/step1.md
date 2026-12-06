# Step 1: session-open-script

## 읽어야 할 파일

- CLAUDE.md, docs/opn-2026-12-06/{PRD,ARCHITECTURE,ADR}.md, docs/opn-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」
- plugins/claude-harness/skills/explain/scripts/learn_path.py — 따를 패턴(사용자 설정 JSON 읽기 · 테스트용 환경 변수 · 없음/깨짐 가르기 · stdout은 결과만, 이유는 stderr)
- hooks/tests/session-open.sh — 이 step의 테스트(검증 세션이 커밋한다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-5 · AC-6 — 지휘와 검증 세션이 같은 스크립트로 세션 여는 명령을 얻는다

## 작업

새 파일 `plugins/claude-harness/scripts/session_open.py` 하나를 만든다(실행 권한 불필요, `python3`로 부른다). 표준 라이브러리만 쓴다.

- 설정 파일: 환경 변수 `CLAUDE_SESSION_OPEN_CONFIG`가 있으면 그 경로, 없으면 `~/.claude/session-open.json`. 꼴 `{"command": "<명령 틀>"}`(ADR-043 결정 1)
- 명령 틀 검사(ADR-043 결정 2, 자리 이름은 그 ADR이 정본이다)
  - 틀 안 `{` + 소문자 · `_` + `}` 꼴은 모두 자리로 본다
  - ADR-043의 자리 여섯 밖의 자리가 있으면 틀림
  - 꼭 있을 자리(`{cwd}` · `{prompt}` · `{effort}`) 중 하나라도 없으면 틀림
  - 자리 바로 앞뒤가 같은 따옴표(`"{x}"` · `'{x}'`)면 틀림
- 하위 명령
  - `render --cwd <값> --name <값> --effort <값> --prompt <값> --track <값> --role <verify|impl|solo>`: 여섯 인자를 모두 받는다(하나라도 없거나 role이 셋 밖이면 사용법 오류). 틀의 자리마다 `shlex.quote(값)`을 넣은 한 줄을 표준 출력에 낸다(끝에 줄바꿈 하나)
  - `show`: 지금 틀을 표준 출력에 그대로 낸다
  - `set <틀>`: 틀을 검사한다. 설정 파일이 없거나, JSON 객체인데 `command`가 없거나 빈 문자열(공백만 포함)일 때만 쓴다. 다른 칸은 남긴다. 같은 폴더 임시 파일에 쓰고 `os.replace`로 바꾼다. 폴더가 없으면 만든다
- 종료 코드 · 출력(1 · 2는 표준 출력을 비우고 이유 한 줄을 표준 오류에)
  - 0: 성공
  - 1: render · show — 설정 없음 · `command` 없음/빈 문자열 · JSON 깨짐 · 객체 아님. set — 이미 `command`가 있음 · 파일이 깨짐(파일은 바이트 하나 바꾸지 않는다)
  - 2: 사용법 오류 · 틀 틀림(render · show는 설정의 틀이, set은 받은 틀이)
- 고정할 규칙
  - 루트 `CLAUDE.md` 「구조」: 플러그인의 훅과 스크립트는 개발 쪽 파일을 불러오지 않는다(import · source)
  - 명령을 실행하지 않는다(ADR-043 결정 3). 외부 명령(subprocess)을 부르지 않는다
  - 값은 반드시 `shlex.quote`로 감싼다. 값이 명령으로 갈리면 안 된다(AC-2)
- 가린 샘플(설정 파일): `{"command": "opener track {track} --role {role} --cwd {cwd} --prompt {prompt} -- --effort {effort} -n {name}"}`

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다(`bash hooks/test.sh --since <테스트 커밋>`)
- 엣지 5축(테스트 이름은 `hooks/tests/session-open.sh`의 ok 첫 단어):
  - 빈 값·경계: `render_empty_command_exit1`
  - 비정상 입력: `render_prompt_no_injection` · `render_unknown_slot_exit2` · `render_required_slot_missing_exit2` · `render_quoted_slot_exit2`
  - 실패 경로: `render_missing_config_exit1` · `render_broken_json_exit1` · `set_broken_file_untouched`
  - 상태 전이: `set_keeps_existing_command` · `set_writes_then_render`
  - 동시성: 해당 없음: 사용자 한 명이 손으로 한 번 쓰는 설정이다
- 정상: `render_fills_all_slots`

## 검증 절차

1. 검증 세션이 판정 스크립트 둘(`tests_unchanged.py <테스트 커밋>` · `tests_pass.py`)을 돌린다. 구현 세션은 테스트를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다
2. 아키텍처 대조 — `docs/opn-2026-12-06/ARCHITECTURE.md` 경계 · 불변 규칙
3. 결과는 검증 세션이 `phases/opn/index.json` step 1에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. `hooks/test-map.tsv`도 고치지 않는다
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지도 쓰지도 않는다. 시험할 때는 `CLAUDE_SESSION_OPEN_CONFIG`로 스크래치 파일을 가리킨다
- 긴 파일은 Write/Edit로 쓴다. 셸 heredoc을 쓰지 않는다. 머지 명령 글자가 든 긴 글(커밋 메시지 · PR 본문)은 Write로 파일에 쓰고 `-F` · `--body-file`로 넘긴다(설치본 가드가 셸 입력의 그 글자를 명령으로 읽는다)

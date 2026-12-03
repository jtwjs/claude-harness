# Step 3: start-status-line

## 읽어야 할 파일

- 루트 `CLAUDE.md` · `.claude/rules/non-obvious-patterns.md`(훅 테스트 마감 줄), `docs/explain-learn-2026-12-03/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「10. 상세 설계」 step 3 행과 ADR-033 결정 4가 이 step의 정본이다)
- `plugins/claude-harness/hooks/conductor-context.sh` 전체 (고칠 파일. `run()` 34~40줄 · 현황 줄 모으기 181~210줄 · 출력 211줄)
- `plugins/claude-harness/skills/explain/scripts/learn_path.py` (step 1 결과. `list` 출력 꼴을 docstring에서 읽는다. 고치지 않는다)
- `hooks/tests/conductor-learn-line.sh` (이 step의 테스트, 검증 세션이 커밋했다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-10
- 이유: 트랙 밖에서 만든 학습용 결과를 지휘가 다음 시작 때 빠짐없이 보게 한다. 지휘가 시작 · 재개 · 압축 뒤 늘 읽는 것은 이 훅 현황뿐이다. 스크립트가 없거나 실패해도 지휘 현황 전체가 깨지면 안 된다(지휘 판정의 조건).

## 작업

### `plugins/claude-harness/hooks/conductor-context.sh`에 현황 끝 한 줄을 더한다

- 자리: 레포 줄을 다 모은 뒤(`for r in repos:` 끝), `print(json.dumps(...))` 앞
- 스크립트 경로: 환경 변수 `CLAUDE_EXPLAIN_LEARN_SCRIPT`가 있으면 그것, 없으면 `here.parent / "skills" / "explain" / "scripts" / "learn_path.py"`(`ts_cmd`와 같은 꼴)
- 부르기: 마감이 남았을 때만 기존 `run([sys.executable, <스크립트>, "list"], os.getcwd())`로 부른다. 새 subprocess 코드를 쓰지 않고 `run()`을 쓴다(마감 · 시간 제한 · 실패 시 None이 거기 있다)
- 줄: 결과가 None이면 줄을 넣지 않는다. 결과 줄 가운데 `.html`로 끝나는 줄 수가 N이고, N ≥ 1이면 이 한 줄을 `lines` 끝에 더한다:
  `[explain] 안 옮긴 학습용 결과 N개 — 목록: python3 <스크립트 경로> list · 경로만 세컨드브레인 세션에 넘긴다`
- 이 부분에서 예외가 나도 나머지 현황이 나가야 한다. 이 블록을 `try: … except Exception: pass`로 감싼다(`release_suffix`를 감싼 꼴)
- 훅 글에 저장 폴더 경로나 설정 파일 이름(`.local/share` · `explain-learn.json`)을 쓰지 않는다. 폴더는 스크립트가 정한다(ADR-033 결정 4)
- 맨 위 머리 주석에 이 줄 하나를 설명하는 한 줄과, 바꿔 끼우는 변수 `CLAUDE_EXPLAIN_LEARN_SCRIPT`를 기존 변수 설명 줄에 더한다

고정할 규칙:

- 루트 `CLAUDE.md` 「구조」: 훅은 개발 쪽 파일을 불러오지 않는다. 부르는 스크립트는 플러그인 안(`skills/explain/scripts/`)이다
- 지휘 자리가 아니면 지금처럼 무출력 · exit 0이다. 이 줄은 지휘 자리 출력 안에서만 생긴다

## Acceptance Criteria

- `bash hooks/test.sh --since <테스트 커밋 sha>` 통과(`.claude/harness.json` `verify.$step.test`). 이 step의 테스트 `hooks/tests/conductor-learn-line.sh`와 기존 지휘 현황 테스트(`[7-f]` · `release-line` · `template-drift`)가 포함된다
- `grep -nE '\.local/share|explain-learn\.json' plugins/claude-harness/hooks/conductor-context.sh` 0건
- 엣지 5축(테스트 이름은 아래 그대로):
  - 빈 값·경계: `learn_line_one_file` · `learn_line_zero_files`
  - 비정상 입력: 해당 없음: 훅 입력은 읽지 않고(`cat >/dev/null`), 스크립트 출력은 줄 수만 센다
  - 실패 경로: `learn_line_script_missing` · `learn_line_script_fails`
  - 상태 전이: 해당 없음: 훅은 상태를 쓰지 않는다
  - 동시성: 해당 없음: 시작 한 번에 한 번 돈다

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/explain-learn-2026-12-03/ARCHITECTURE.md` 「경계 · 의존 방향」(훅은 스크립트가 없거나 실패해도 멈추지 않는다).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/explain-learn/index.json`의 step 3에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 훅을 손으로 돌려 볼 때도 `CLAUDE_CONDUCTOR_CONFIG` · `CLAUDE_EXPLAIN_LEARN_CONFIG`를 임시 파일로 돌린다.
- 이 한 줄 밖의 훅 동작(레포 줄 · 이슈 줄 · 마감 값 · 기록)과 `hooks/lib/conductor.py`는 고치지 않는다. 소유 경로가 이 한 줄까지만 넓혀졌다(지휘 판정 §6).

# Step 2: rewrite-script-paths

## 읽어야 할 파일

- CLAUDE.md, docs/fep-2026-12-16/{PRD,ARCHITECTURE,ADR}.md
- `docs/fep-2026-12-16/DESIGN-DOC.md` 「10. 상세 설계」 — 바꾸는 꼴 · `sdd` 지시 줄 새 문장
- `plugins/claude-harness/bin/claude-harness` — step 1 결과(`root` 계약)
- `hooks/tests/plugin-paths.sh` — 원칙 문서 경로는 `${CLAUDE_PLUGIN_ROOT}/docs/principles/` 그대로여야 한다(이 테스트를 깨지 않는다)
- `hooks/tests/plugin-entry.sh` — 이 step 테스트(검증 세션이 커밋함, 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-4 · AC-5 — 세션이 실제로 복사해 부르는 스크립트 경로 줄이 버전과 상관없는 글자가 되고, `sdd`가 손 치환을 시키지 않게 한다

## 작업

- 바꿀 곳 찾기(이 명령이 낸 곳이 전부다, 3776bf1 기준 47곳):

  ```bash
  cd plugins/claude-harness && /usr/bin/grep -rnE '\$\{CLAUDE_PLUGIN_ROOT\}/[^ `")]*\.(py|sh)' --exclude-dir=hooks .
  ```

  - `.md` 21개 파일 45곳: `skills/**/SKILL.md` · `skills/**/references/*.md` · `templates/.claude/references/track-brief.md`
  - `scripts/local_verify.py:7` · `:78` 쓰는 법 2곳
- 바꾸는 꼴(ADR-062 결정 2): `${CLAUDE_PLUGIN_ROOT}/<경로>.py` · `.sh` → `$(claude-harness root)/<경로>.py` · `.sh`. 앞뒤 따옴표 · 백틱 · 나머지 글자는 그대로 둔다
  - 예: `python3 "${CLAUDE_PLUGIN_ROOT}/skills/sdd/scripts/gate.py" docs/x` → `python3 "$(claude-harness root)/skills/sdd/scripts/gate.py" docs/x`
  - 예: `` `L="${CLAUDE_PLUGIN_ROOT}/hooks/lib/ledger.py"` `` → `` `L="$(claude-harness root)/hooks/lib/ledger.py"` ``
- 바꾸지 않을 곳(ADR-062 결정 3 · 불변 규칙): `.md`를 가리키는 `${CLAUDE_PLUGIN_ROOT}` 줄 · `plugins/claude-harness/hooks/` 아래 전부 · `docs/principles/` 경로
- `plugins/claude-harness/skills/sdd/SKILL.md:45`의 문장 「경로로 읽은 단계 스킬 본문의 `CLAUDE_PLUGIN_ROOT` 변수 자리는 치환되지 않고 셸에도 그 변수가 없다 — 그 자리를 `${CLAUDE_PLUGIN_ROOT}`로 바꿔 읽고 명령에도 이 값을 넣는다(루트를 따로 찾지 않는다).」를 아래로 바꾼다. 같은 줄 앞 문장(「단계 스킬은 … Skill 도구로 부르면 오류가 난다.」)과 뒤 문장(「`commit` · `pr-write`는 Skill 도구로 부른다.」)은 그대로 둔다:
  - 「경로로 읽은 단계 스킬 본문의 `CLAUDE_PLUGIN_ROOT` 변수 자리는 치환되지 않고 셸에도 그 변수가 없다. 읽을 문서는 `claude-harness root` 출력으로 바꿔 읽는다. 스크립트 줄은 이미 `$(claude-harness root)`를 거친다.」
  - 버전 번호가 든 경로를 적지 않는다
- 겹침: 트랙 `idc`가 `skills/pr-write/SKILL.md` · `skills/commit/SKILL.md`를 고칠 수 있다. 이 step은 그 파일에서도 스크립트 경로 줄만 바꾼다. 다른 줄은 건드리지 않는다

## Acceptance Criteria

- 위 찾기 명령 출력 0줄(구현 세션이 돌려도 된다)
- `verify.$step.test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 글 바꾸기라 입력 값이 없다
  - 비정상 입력: 해당 없음: 같음
  - 실패 경로: `entry_no_plugin_root_script_paths`(남은 줄이 있으면 파일:줄을 내며 실패)
  - 상태 전이: 해당 없음: 상태가 없다
  - 동시성: 해당 없음
  - 지시 줄(AC-5): `entry_sdd_no_manual_version_path`

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 찾기 명령 · `python3 -m py_compile plugins/claude-harness/scripts/local_verify.py`는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/fep-2026-12-16/ARCHITECTURE.md` 「불변 규칙」(훅 · 원칙 경로 그대로).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/fep/index.json`에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 「옛 표기 grep 0」은 `plugins/claude-harness/`(훅 뺌)만 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 문장을 다듬거나 옆 줄을 「개선」하지 않는다. 경로 글자만 바꾼다(`sdd` 한 문장 빼고).

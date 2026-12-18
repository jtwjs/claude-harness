# Step 5: review-fix-1

PR-1 새 맥락 리뷰(머리 a5cfc14) 🟡 2와 🟢를 고친다. 🟡 하나(계약을 못 읽을 때 검사)는 설계서 「9. 열린 질문」 10번 답(B)대로 한다 — ADR-071 결정 8 · PRD AC-13.

## 읽어야 할 파일

- CLAUDE.md, docs/mrg-2026-12-18/{PRD,ARCHITECTURE,ADR}.md(ADR-071 결정 8 · PRD AC-3 · AC-13), docs/mrg-2026-12-18/DESIGN-DOC.md 「11. 공통 관심사」 보안 칸 · 「9. 열린 질문」 10번
- `docs/hook-authoring.md` — 훅을 고치기 전에 읽는다(고치는 줄에 걸린 기준만 맞춘다)
- 고칠 파일: `plugins/claude-harness/hooks/identifier-check.sh` · `plugins/claude-harness/hooks/lib/paths.py` · `plugins/claude-harness/skills/project-new/scripts/kit_source.py` · `plugins/claude-harness/skills/project-new/SKILL.md` · `plugins/claude-harness/hooks/lib/identifier_check.py`(docstring 한 줄) · `README.md:98` · `docs/glossary.md:48`
- 이 step의 테스트(검증 세션이 커밋한다, 고치지 않는다): `hooks/tests/identifier-check.sh` 「옛 자리 안내는 막을 때만」 · 「CLAUDE_PRIVATE_WORDS 는 계약 자리보다 앞선다」 · 「계약 파일을 못 읽으면 내보내는 명령만 막고」 · `hooks/tests/paths-contract.sh` 「계약을 못 읽으면 private-list 도 종료 2」 · `hooks/tests/kit-source.sh` 「접두 뒤가 X.Y.Z 가 아니면」

## 의도

- 훅은 Bash 호출마다 돈다. 옛 자리 안내를 막을 때(종료 2)만 내서, 내보내지 않는 명령 · 걸린 것 없는 push에는 소리를 내지 않는다(리뷰 🟡 a5cfc14-2). AC-3의 「안내 한 줄」은 막을 때의 알림에 붙는다
- `private-list`가 계약을 못 읽으면 종료 2를 내서 「목록 없음」(종료 0 · 빈 출력)과 갈린다. 계약 값의 타입이 틀려도 트레이스백 없이 같은 갈래로 간다
- 훅은 계약을 못 읽으면 내보내는 명령만 막고 다른 Bash는 통과시킨다. 기록은 `error`(리뷰 🟡 a5cfc14-1, ADR-071 결정 8 · AC-13). 설계 「검사가 꺼지는 쪽으로 바뀌지 않는다」를 지킨다
- 🟢: project-new에서 `ref`가 실패하면 degit을 부르지 않는다 · `ref`는 접두 + X.Y.Z 태그만 받는다

## 작업

- `paths.py`
  - `private-list`: 계약을 못 읽으면 stderr 한 줄(지금 꼴 「paths: 계약 파일을 못 읽음 (…)」)과 종료 2. 모듈 docstring의 「늘 종료 0」을 고친다
  - 계약 값의 타입이 틀리면(`local.dir` · `local.legacyDir` · `local.privatePatterns` · `local.machine`이 문자열이 아님 · `local` · `machineDefaults`가 객체가 아님) `ContractUnreadable`로 다룬다. `get` · `machine` · `private-list` 모두 트레이스백 없이 종료 2
- `identifier-check.sh`
  - 환경 변수가 없을 때 목록 경로를 풀면서 `private-list`의 stderr(옛 자리 안내 · 오류 줄)를 버린다. 경로는 지금처럼 stdout 한 줄
  - 검사 결과가 종료 2(막음)이고 환경 변수가 없을 때만, 옛 자리 안내를 stderr에 한 줄 낸다. 방법은 정해 두지 않는다(예: 막았을 때만 `private-list`를 한 번 더 불러 stdout을 버리고 stderr를 흘린다). 막지 않은 호출에서 python을 더 띄우지 않는다
  - `private-list`가 0이 아닌 종료면(계약을 못 읽음) `HOOK_RESULT=error`로 두고, 명령이 내보내는 명령(`identifier_check.py`가 이미 가르는 `git push` · `gh` PR · 이슈 본문)이면 종료 2, 아니면 종료 0. 막을 때 stderr 알림은 「🚫 차단됨:」으로 시작하고 「경로 계약 파일을 못 읽어 비공개 목록 자리를 모른다」는 사실과 고치는 길(플러그인을 다시 깔거나 `CLAUDE_HARNESS_PATHS`를 고친다)을 쓴다. 목록 낱말 · 홈 절대 경로를 쓰지 않는다. 내보내는 명령인지 가르는 일은 `identifier_check.py`에 갈래(예: 목록 경로 대신 넘기는 옵션)를 더해 그 판정 코드를 그대로 쓴다. 셸에서 명령 글자를 따로 가르지 않는다
  - 이 갈래는 「막을 때만 안내」의 예외가 아니다 — 옛 자리 안내는 계약을 읽은 경우에만 있다
  - 19행 주석 「(하네스 레포 ADR-071 ARCHITECTURE 가 받아들인 대가)」는 ARCHITECTURE가 python을 띄우는 비용만 적었으니 「python3 없음 경고가 목록이 없는 맥에서도 날 수 있다」로 사실만 남긴다
- `kit_source.py`
  - `ref <kit> <태그>`: 태그가 접두로 시작하고 접두 뒤가 X.Y.Z(`tags`가 쓰는 `SEMVER`)일 때만 받는다. 아니면 지금 꼴 메시지로 종료 1
  - `kit_list`: 목록 항목이 객체가 아니면 건너뛴다(지금은 `it.get`에서 예외)
- `project-new/SKILL.md` §2 degit 줄: `ref` 출력을 먼저 변수로 받고, 실패하면 멈춘 뒤 degit에 넘기는 꼴로 쓴다(예: `src=$(python3 "$(claude-harness root)/skills/project-new/scripts/kit_source.py" ref <kit> <ref>) || 멈춤` 다음 줄 `npx --yes degit "$src" <대상 경로>`). 「ref 없이 degit 하지 않는다」가 실패 갈래에서도 참이 되게 한다
- `identifier_check.py` docstring · `README.md:98` · `docs/glossary.md:48`: 옛 자리 안내를 「막을 때 옮기라는 안내를 붙인다」로 고친다. `docs/glossary.md:48`의 「(환경 변수 `CLAUDE_PRIVATE_WORDS`로 바꿈)」 괄호를 첫 문장의 새 자리 경로 바로 뒤로 옮긴다
- CRITICAL: 스킬 안 스크립트 경로는 `$(claude-harness root)/…` 꼴(하네스 레포 ADR-062). 플러그인 파일의 ADR 번호는 「하네스 레포 ADR-NNN」. 표준 라이브러리만. 알림에 목록 낱말 원문 · 홈 절대 경로를 쓰지 않는다
- `docs/changes/0.85.0.md` · `docs/mrg-2026-12-18/PRD.md` AC-3 글은 검증 세션이 고친다. 이 step에서 고치지 않는다

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `idc-legacy-notice-only-when-blocked`(걸린 것 없는 push · 내보내지 않는 명령은 출력 없음)
  - 비정상 입력: `paths-private-list-unreadable-exit2`(JSON이 아님 · 값 타입 틀림) · `kit-source-ref-non-semver-exit1`
  - 실패 경로: `idc-contract-unreadable-blocks-outgoing-only`(AC-13) · `idc-legacy-list-path-notice`(막을 때는 안내가 붙는다, 지금 테스트 그대로)
  - 상태 전이: `idc-env-list-wins-over-contract`(지금도 통과 — 두 갈래로 나뉜 목록 자리 풀이의 회귀를 지킨다)
  - 동시성: 해당 없음: 읽기만 한다
- 본 동작: 해당 없음(고침 step)

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 대조 — 훅은 플러그인 안 `lib/paths.py` · `lib/identifier_check.py`만 부른다. 계약을 읽은 경우 막지 않은 호출의 python 띄우기 수가 지금보다 늘지 않는다.
3. 결과는 검증 세션이 `phases/mrgi-paths/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/` · `docs/changes/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/` 아래 실제 목록 파일을 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.

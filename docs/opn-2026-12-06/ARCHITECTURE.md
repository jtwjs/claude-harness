# ARCHITECTURE — 세션 여는 명령 설정 (opn)

## 개요

- 플러그인 공용 스크립트 하나를 더하고, 세션을 여는 글 넷(지휘 · `sdd` · 지시문 틀 · `harness-init`)이 그 스크립트를 가리키게 바꾼다. 레포 구조는 루트 `CLAUDE.md` 「구조」 절 (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  H[skills/harness-init 지휘 자리 모드 ✏️<br/>비었으면 묻고 쓴다]
  C[skills/conductor dispatch 트랙 세션 열기 ✏️]
  V[skills/sdd 구현 세션 열기 ✏️]
  T[templates track-brief ✏️<br/>여는 법 칸 지움]
  S[scripts/session_open.py 🆕<br/>render · set]
  F[(~/.claude/session-open.json<br/>command 칸)]
  H --> S
  C --> S
  V --> S
  S --> F
```

- 스크립트: 설정을 읽어 틀에 값을 채운 명령 한 줄을 내거나(render), 빈 설정에 틀을 쓴다(set). 실행하지 않는다 (← 4. 고른 안과 버린 안)
- 글: 언제 · 무슨 값으로 스크립트를 부르고, 나온 한 줄을 Bash로 부르는지 적는다 (← 10. 상세 설계)

## 데이터 흐름

- 세션(지휘 · 검증)이 값 여섯을 인자로 넘긴다 → 스크립트가 설정 파일을 읽는다 → 틀 검사 → 자리마다 셸 따옴표로 감싼 값 → 표준 출력 한 줄 → 세션이 그 줄을 Bash로 부른다 (← 3. 전체 구조)

## 경계 · 의존 방향

- 스크립트는 플러그인 안에 있고 개발 쪽 파일을 불러오지 않는다(루트 `CLAUDE.md` 의존 방향) (← 검증 세션)
- 스크립트는 지휘 설정 `conductor.json`과 `seat_setup.py`를 읽지도 고치지도 않는다 (← 4. 고른 안과 버린 안)
- 하네스 글에는 여는 도구 이름 · 이 맥의 명령 값을 두지 않는다(ADR-036 S7) (← 우리 칸)

## 상태 관리 규약

- 설정 파일의 정본은 사용자다. 스크립트는 파일이 없을 때만 쓴다(set). 있으면 덮어쓰지 않는다 (← 8. 상황별 동작)

## 불변 규칙

- 값은 늘 셸 따옴표로 감싼다. 값이 명령으로 갈리지 않는다 (← 8. 상황별 동작)
- 칸이 비면 render는 아무것도 내지 않는다. 기본 명령은 없다 (← 4. 고른 안과 버린 안)
- 스크립트는 명령을 실행하지 않는다 (← 4. 고른 안과 버린 안)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/scripts/session_open.py` | 새 파일. render · set | 10. 상세 설계 |
| `hooks/tests/session-open.sh` | 새 테스트(AC-1~6) | 테스트 계획 |
| `hooks/test-map.tsv` | 스크립트 · 테스트 줄 둘 더함 | 테스트 계획 |
| `plugins/claude-harness/skills/sdd/SKILL.md` | 「구현 세션 열기」 명령 줄 | 10. 상세 설계 |
| `plugins/claude-harness/skills/conductor/references/dispatch.md` | 「트랙 세션 열기」 명령을 찾는 곳 · 넘길 값 · 못 열 때 | 10. 상세 설계 |
| `plugins/claude-harness/templates/.claude/references/track-brief.md` | 「구현 세션 여는 법」 행 지움 | 10. 상세 설계 |
| `plugins/claude-harness/skills/harness-init/SKILL.md` | 지휘 자리 모드에 묻는 단계 | 10. 상세 설계 |
| `docs/herdr-seat-2026-12-05/ADR.md` | ADR-036 머리에 갱신 한 줄 | 맥락 |

## 요청 하나 따라가기

- 검증 세션이 첫 테스트 커밋 뒤 구현 세션을 연다 → `session_open.py render --cwd <worktree> --name <레포>-<트랙>-impl --effort <구현 값> --prompt "<지시문 경로>를 읽고 세션 역할: 구현으로 실행" --track <레포>-<트랙> --role impl` → 설정의 틀에 따옴표 친 값이 들어간 한 줄 → 검증 세션이 그 줄을 Bash로 부른다 → 사람이 보는 칸에 구현 세션이 뜬다 (← 8. 상황별 동작)

## 테스트 전략

- `hooks/tests/session-open.sh`가 `CLAUDE_SESSION_OPEN_CONFIG`로 임시 설정을 가리키고 스크립트를 직접 부른다. AC-2는 채운 줄을 `bash -c`로 돌리되, 틀의 명령 자리는 인자를 받아 적기만 하는 임시 스크립트다. 실제 여는 명령은 실제 환경 step에서만 부른다 (← 테스트 계획)

## 배포와 롤백

- 다음 릴리스에 실린다. 지휘를 쓰는 사람은 실린 뒤 `harness-init` 지휘 자리 모드로 칸을 채운다. 롤백은 이 PR 커밋 되돌리기다. 사용자가 만든 설정 파일은 남아도 아무도 읽지 않는다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 결정

- 스크립트는 채운 한 줄만 내고 실행하지 않는다(open-render-only). 결정 주체: 트랙(ADR-026) (← 4. 고른 안과 버린 안)
- `harness-init`은 지휘 자리 모드에서만 묻는다(open-ask-in-seat). 결정 주체: 트랙(ADR-026) (← 4. 고른 안과 버린 안)

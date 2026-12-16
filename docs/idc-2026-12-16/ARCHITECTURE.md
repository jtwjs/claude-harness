# ARCHITECTURE — idc: 내보내기 전 식별자 검사

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(2판 최종본) · [PRD.md](PRD.md) · [ADR.md](ADR.md)의 ADR-061. 줄 번호는 3776bf1(0.73.0) 기준 (← 검증 세션)

## 개요

플러그인 PreToolUse(Bash) 훅을 하나 더한다. 훅은 목록 파일이 있을 때만 검사 스크립트를 부르고, 스크립트는 나가는 명령(git push · `gh pr/issue` 쓰기)의 내보낼 글에서 목록 낱말과 홈 경로를 찾아 종료 2로 멈춘다. 다른 훅 · 스킬은 바뀌지 않는다 (← 1. 한 줄 요약 · 3. 전체 구조)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  HJ["hooks/hooks.json<br/>PreToolUse Bash에 한 줄"]:::chg
  BD["hooks/block-dangerous-bash.sh<br/>그대로"]
  IC["hooks/identifier-check.sh(새)<br/>목록 없으면 끝 · 훅 기록"]:::new
  PY["hooks/lib/identifier_check.py(새)<br/>나가는 명령 고르기 · 글 읽기 · 비교"]:::new
  HL["hooks/lib/hook-log.sh<br/>그대로"]
  T["hooks/tests/identifier-check.sh(새)"]:::new
  HJ --> BD
  HJ --> IC
  IC --> HL
  IC --> PY
  T --> IC
  T --> HJ
  classDef new fill:#e6f4ea,stroke:#1e8e3e
  classDef chg fill:#fef7e0,stroke:#f9ab00
```

- `hooks/hooks.json`: 훅 등록. PreToolUse `Bash` matcher의 `hooks` 배열 끝에 `identifier-check.sh`를 더한다 (← 10. 상세 설계)
- `hooks/identifier-check.sh`: 셸 입구. 목록 파일이 없으면 python을 띄우지 않고 종료 0. python3이 없으면 stderr 한 줄 · 종료 0. 그 밖에는 훅 입력을 스크립트에 넘기고 종료 코드를 그대로 돌려준다. 결과를 훅 기록에 남긴다(걸린 개수만) (← 10. 상세 설계 · 11. 공통 관심사)
- `hooks/lib/identifier_check.py`: 검사 본체. 표준 라이브러리만. 목록 읽기 · 나가는 명령 고르기 · push 글과 gh 글 읽기 · 비교 · 알림을 맡는다 (← 10. 상세 설계)
- 이 층은 git과 파일 시스템을 읽기만 한다. 레포 · 목록 파일에 쓰지 않는다 (← 검증 세션)

## 데이터 흐름

```mermaid
flowchart LR
  IN["훅 입력 JSON<br/>tool_input.command · cwd"] --> SH["identifier-check.sh"]:::new
  LF[("목록 파일<br/>레포 밖")] --> SH
  SH --> PY["identifier_check.py"]:::new
  LF --> PY
  ENV["$HOME"] --> PY
  PY -->|push| GIT["git rev-list · git log -p<br/>--not --remotes"]
  PY -->|gh 쓰기| BF["명령 글자 · --body-file 파일"]
  GIT --> CMP{"NFC · casefold<br/>글자 포함"}
  BF --> CMP
  CMP --> OUT["종료 0 · 또는 종료 2 + stderr 알림"]
  classDef new fill:#e6f4ea,stroke:#1e8e3e
```

## 경계 · 의존 방향

- 플러그인 훅은 개발 쪽 파일(루트 `hooks/` · `scripts/`)을 불러오지 않는다 (← 우리 칸)
- `identifier_check.py`는 다른 `hooks/lib/` 모듈을 불러오지 않는다. `identifier-check.sh`는 `lib/hook-log.sh`만 불러온다 (← 검증 세션)
- `block-dangerous-bash.sh`와 서로 부르지 않는다. 두 훅은 Claude Code가 각각 부른다 (← 검증 세션)

## 상태 관리 규약

- 상태가 없다. 훅 호출마다 목록 파일 · git을 새로 읽는다. 훅 기록 한 줄 말고는 쓰는 곳이 없다 (← 검증 세션)

## 불변 규칙

- 실제 낱말 목록은 레포에 들어가지 않는다. 테스트 · 픽스처 · 문서는 지어낸 낱말만 쓴다 (← 우리 칸)
- 목록 파일이 없으면 동작이 0.73.0과 같다(종료 0, 출력 없음) (← 6. 목표와 비목표)
- 알림 · 훅 기록에 낱말 원문을 쓰지 않는다 (← 11. 공통 관심사)
- 명령 안 우회 접두어를 받지 않는다 (← 4. 고른 안과 버린 안)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/hooks/identifier-check.sh` | 새로 만든다 | (← 10. 상세 설계) |
| `plugins/claude-harness/hooks/lib/identifier_check.py` | 새로 만든다 | (← 10. 상세 설계) |
| `plugins/claude-harness/hooks/hooks.json` | PreToolUse `Bash`에 한 줄 더한다 | (← 10. 상세 설계) |
| `hooks/tests/identifier-check.sh` | 새 테스트(AC-1 ~ AC-13) | (← 테스트 계획) |
| `hooks/test-map.tsv` | `lib/identifier_check.py` → 새 테스트 한 줄 | (← 10. 상세 설계) |
| `README.md` | 훅 표 한 줄 · 훅 개수 · python3 안내 · 「모든 레포에서 도는 훅」 줄(소유 경로 밖, 지휘 승인 2026-12-16) | (← 검증 세션) |
| `docs/glossary.md` | 「목록 파일」 · 「나가는 명령」 두 줄(소유 경로 밖, 지휘 승인 2026-12-16) | (← 검증 세션) |
| 버전 파일 셋 · `docs/changes/0.75.0.md` | 0.75.0 · 목록 파일 꼴과 켜는 법 | (← 12. 배포와 롤백) |

## phase 나눔

- phase 1개(`phases/idc/`), 구현 세션 하나. 동시에 도는 phase 없음. step 1 push 출구 · 훅 등록 → step 2 gh 쓰기 출구 → step 3 실제 환경. 두 step이 같은 파일(`identifier_check.py`)을 고쳐 차례로 간다 (← 검증 세션)

## 요청 하나 따라가기

AI가 `git push -u origin HEAD`를 부른다 → Claude Code가 PreToolUse `Bash` 훅 둘을 부른다 → `identifier-check.sh`가 목록 파일이 있음을 본다 → `identifier_check.py`가 조각 `git push -u origin HEAD`를 push 조각으로 고른다 → 레포 폴더 = 훅 입력 `cwd`, 대상 = `HEAD` → `git rev-list HEAD --not --remotes`로 커밋 3개 → `git log -p`로 커밋마다 메시지 · 새 경로 · 더한 줄 → 커밋 둘째의 `docs/a.md:12` 더한 줄에 목록 2째 줄 낱말 → stderr `🚫 차단됨 …` · `- abc1234 docs/a.md:12 — 목록 2째 줄` → 종료 2 → Claude Code가 명령을 막고 알림을 AI에 보인다 (← 8. 상황별 동작 · 10. 상세 설계)

## 테스트 전략

- `hooks/tests/identifier-check.sh` 하나. `hooks/test.sh`가 source하는 꼴(`ok` · `bad`, `$TMP`)을 따른다 (← 테스트 계획)
- 테스트마다 임시 폴더에 가짜 HOME · 가짜 목록 파일(`CLAUDE_PRIVATE_WORDS`) · 임시 git 레포와 가짜 원격(bare 레포)을 만든다. 원격에 밀어 둔 커밋은 push할 커밋에서 빠지는 것을 함께 본다 (← 테스트 계획)
- 훅에는 Claude Code 훅 입력 꼴 JSON을 표준 입력으로 넣고 종료 코드 · stderr를 단언한다. 실제 push는 하지 않는다 (← 테스트 계획)
- 낱말은 지어낸 것(`zorblat` · `qelvin`)만 쓴다 (← 우리 칸)

## 배포와 롤백

- 배포: 플러그인 0.75.0. 사용자가 목록 파일을 만들어야 켜진다 (← 12. 배포와 롤백)
- 롤백: 목록 파일을 지우면 그 자리에서 꺼진다. 코드는 `hooks.json` 한 줄을 지운 버전으로 되돌린다. 데이터 변경 없음 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 알림에 낱말 원문 대신 목록 줄 번호를 쓴다 · 주체: 검증 세션(구현 선택) (← 11. 공통 관심사)
- 스크립트 예외는 멈춤(종료 2), python3 없음은 통과 + stderr 한 줄 · 주체: 검증 세션(구현 선택, `block-dangerous-bash.sh`와 같은 꼴) (← 10. 상세 설계)
- 새 훅 파일로 둔다(`block-dangerous-bash.sh`에 넣지 않는다) · 주체: 검증 세션(구현 선택) (← 10. 상세 설계)

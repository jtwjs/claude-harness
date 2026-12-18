# ARCHITECTURE — tsh

> 원문은 같은 폴더 `DESIGN-DOC.md`다. 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다.

## 개요

층은 그대로다. 개발 쪽 테스트 고르기(`hooks/test_pick.py`)와 플러그인 판정 스크립트(`tests_pass.py`) 두 곳의 안쪽 규칙만 바뀐다. 의존 방향(개발 쪽 → 플러그인)도 그대로다 (← 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  subgraph PLUGIN[플러그인]
    TP[★ tests_pass.py<br/>같은 커밋 기록]
  end
  subgraph DEV[개발 쪽]
    TS[hooks/test.sh]
    PK[★ hooks/test_pick.py<br/>바뀐 줄 고르기]
    MAP[★ hooks/test-map.tsv<br/>머리 설명]
    TT[hooks/tests/*]
  end
  TP -->|harness.json $step.test| TS
  TS --> PK
  PK --> MAP
  TS --> TT
```

★ = 이번에 바뀌는 칸. 판정 스크립트는 레포의 `verify` 명령 글자만 부르고 개발 쪽 파일을 불러오지 않는다 (← 검증 세션)

## 데이터 흐름

```mermaid
flowchart LR
  H[머리 커밋 · 트리 상태] --> TP[tests_pass.py]
  R[(git 폴더 안<br/>tests-pass 기록)] <--> TP
  TP -->|건너뛰지 않으면| CMD[test.sh --since 시작점]
  CMD --> PK[test_pick.py]
  OLD[since의 옛 표] --> PK
  NEW[지금 표] --> PK
  PK -->|pick / all| CMD
```

## 경계 · 의존 방향

- 플러그인 스크립트는 개발 쪽 파일을 불러오지 않는다. 판정 스크립트가 아는 것은 `harness.json`의 명령 글자뿐이다 (← 우리 칸)
- 같은 커밋 기록은 커밋하지 않는 git 폴더 안 파일이다. 레포 파일 · 사용자 설정 폴더에 쓰지 않는다 (← 상세 설계)

## 상태 관리 규약

- 기록은 판정이 모두 통과하고 판정 앞뒤로 트리가 깨끗하고 머리 커밋이 그대로일 때만 쓴다. 한 파일에 마지막 통과 하나만 둔다 (← 상세 설계)
- 기록을 못 읽거나 깨졌으면 기록 없음으로 본다 (← 상황별 동작)

## 불변 규칙

- 고르기는 판단할 수 없으면 전부를 돈다(놓치는 쪽이 아니라 느린 쪽으로) (← 상황별 동작)
- 고른 묶음이 하나도 없으면 전부를 돈다. 「0개 돌고 통과」를 내지 않는다 (← 상황별 동작)
- 판정은 트리에 변경이 있으면 기록을 읽지도 쓰지도 않는다 (← 상황별 동작)
- 실패한 판정은 기록하지 않는다 (← 상황별 동작)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `hooks/test_pick.py` | 더한 줄 대신 바뀐 줄(줄 단위 맞추기)을 검사해 묶음을 고른다. `@` 바뀐 줄 처리 | 고른 안과 버린 안 |
| `hooks/test-map.tsv` | 머리 설명 줄을 새 규칙으로 고친다 | 목표 |
| `hooks/tests/test-pick.sh` | 고친 줄 · `@` 줄 · 지운 줄 · 오타 케이스 | 테스트 계획 |
| `plugins/claude-harness/skills/sdd/scripts/tests_pass.py` | 같은 커밋 기록 읽기 · 쓰기 | 고른 안과 버린 안 |
| `hooks/tests/test_sdd_checks.py` | 같은 커밋 다시 판정 케이스 | 테스트 계획 |
| `hooks/test.sh` · `hooks/tests/*` | 지울 목록대로 테스트를 지운다(검증 세션) | 목표 |
| `docs/test-trim-2026-11-30/ADR.md` | 머리 「갱신:」 한 줄 · 「기준을 쓰는 방법」 한 줄 | 열린 질문 |
| `plugin.json` · `.claude/harness.json` | 버전 | 검증 세션 |

## 요청 하나 따라가기

지난 트랙 꼴: 브랜치가 표의 `identifier_check.py` 줄에 `tests/worktree-guard.sh`를 더한 뒤 구현 커밋을 올렸다 (← 문제)

1. 검증 세션이 `tests_pass.py`를 부른다. 트리가 깨끗하고 기록이 없다 → 명령을 돌린다
2. `test.sh --since <시작점>` → `test_pick.py`가 바뀐 파일 둘(표 · 구현 파일)을 본다
3. 표: 옛 표와 맞춰 보니 바뀐 줄은 `identifier_check.py` 줄 하나 → 그 줄 검사 통과 → 묶음 `tests/identifier-check.sh tests/worktree-guard.sh`. 표 줄이 낸 `all`은 뺀다
4. 구현 파일: 표대로 고른다
5. 고른 테스트만 돈다 → 통과 → 기록을 쓴다
6. 같은 커밋에서 판정을 다시 부르면 1에서 기록과 맞아 「이미 통과」로 끝난다

## 테스트 전략

- 고르기는 임시 git 레포에서 `test_pick.py`만 부른다(`hooks/tests/test-pick.sh`, 고른 묶음은 돌리지 않는다) (← 테스트 계획)
- 판정은 임시 git 레포에서 부른 횟수를 파일에 적는 가짜 명령으로 본다(`hooks/tests/test_sdd_checks.py`) (← 테스트 계획)

## 배포와 롤백

- 개발 쪽(`test_pick.py` · 표)은 머지하면 바로 쓴다. 되돌리기: 커밋 되돌림 (← 배포와 롤백)
- 판정 스크립트는 플러그인이라 버전을 올려 릴리스한다. 되돌리기: 되돌림 커밋 + 패치 릴리스. 남은 기록 파일은 옛 판정이 읽지 않아 해가 없다 (← 배포와 롤백)

## ADR 문턱을 넘지 않은 결정

- 지울 테스트는 검증 세션이 지우고, 목록과 테스트 출력 이름을 스크립트로 맞춘 뒤 새 맥락 리뷰가 그 대조를 다시 본다. 주체: 트랙 제안 · 지휘 수용(2026-12-18). ADR-030 T7과 다른 점은 ADR-070 (← 고른 안과 버린 안)
- 지운 테스트 중 큰 피해 동작((가) ~ (마))을 보던 것만, 임시 복사본에서 대상 코드를 한 곳씩 망가뜨려 남는 테스트가 실패하는지 본다. 못 잡으면 그 테스트를 지우지 않는다. 주체: 트랙 제안 · 지휘 수용(2026-12-18) (← 고른 안과 버린 안)

## phase 나눔

- phase 하나(`tsh`), 구현 세션 하나, 동시에 도는 phase 없음. step 1 · 2는 구현 세션이, step 3(테스트 지우기) · 4(측정 · 실제 환경)는 검증 세션이 한다. 바꿀 파일은 「코드 지도」 그대로다 (← 검증 세션)

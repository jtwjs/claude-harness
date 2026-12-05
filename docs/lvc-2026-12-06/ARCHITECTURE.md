# ARCHITECTURE — lvc

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md). 줄 번호는 c3d4fd7 기준이다.
> 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다.

## 개요

- 플러그인에 스크립트 하나를 더하고, `pr-write` 글이 그것을 부르며, 하네스 레포 스크립트는 그것을 부르는 껍데기가 된다 (← 전체 구조)
- 의존 방향은 그대로다. 개발 쪽(`scripts/local-verify.sh`)이 플러그인 스크립트를 부른다. 플러그인 스크립트는 같은 플러그인의 `scripts/base-branch.sh`만 부르고 개발 쪽을 부르지 않는다 (← 검증 세션)
- phase는 `lvc` 하나다(PRD 하나 = phase 하나). 나눔 모드 (← 검증 세션)

## 계층 배치

```mermaid
flowchart TB
  subgraph plugin[플러그인]
    LV[scripts/local_verify.py<br/>새로]:::changed
    BB[scripts/base-branch.sh<br/>그대로]
    PW[skills/pr-write/SKILL.md<br/>2.5단계 더함]:::changed
    PM[hooks/lib/pr_merge_ok.py<br/>그대로]
  end
  subgraph dev[개발 쪽 · 하네스 레포]
    SH[scripts/local-verify.sh<br/>껍데기로]:::changed
  end
  CFG[(레포 .claude/harness.json<br/>verify)]
  GH[(GitHub<br/>커밋 상태)]
  PW --> LV
  SH --> LV
  LV --> BB
  LV --> CFG
  LV -- 통과 때 1번 --> GH
  PM -- statusCheckRollup --> GH
  classDef changed stroke-width:3px
```

- 플러그인 스크립트: 레포 확인 · 명령 고르기 · 실행 · 상태 올리기를 한 파일에서 한다 (← 상세 설계)
- `pr-write`: 언제 부르고 종료 코드마다 무엇을 하는지 정한다 (← 상세 설계)
- 껍데기: 레포 루트로 가서 플러그인 스크립트를 `exec`한다 (← 상세 설계)

## 데이터 흐름

```mermaid
flowchart LR
  A[git 루트] --> B{workflows에<br/>pull_request?}
  B -- 예 --> X3[종료 3]
  B -- 아니오 --> C{status 깨끗?}
  C -- 아니오 --> X1[종료 1]
  C -- 예 --> D[harness.json verify<br/>→ 폴더마다 lint · test]
  D --> E[명령 실행]
  E -- 실패 --> X1
  E -- 통과 --> F{머리 · 트리 그대로?}
  F -- 아니오 --> X1
  F -- 예 --> G[gh api statuses<br/>local-test success]:::changed
  G -- 실패 --> X1
  G -- 성공 --> OK[출력 끝 · 종료 0]
  classDef changed stroke-width:3px
```

## 경계 · 의존 방향

- 플러그인 스크립트는 `tests_pass.py`를 import하지 않는다. 명령 고르기 규칙을 직접 가진다(ADR-039 D5) (← 고른 안과 버린 안)
- 플러그인 스크립트는 하네스 레포 파일(`hooks/test.sh` 등)을 이름으로 부르지 않는다. 레포 `verify`에 적힌 명령만 돈다 (← 검증 세션)
- 머지 가드는 읽기만 하는 쪽이다. 이 트랙은 가드를 고치지 않는다 (← 비목표)

## 상태 관리 규약

- 상태는 커밋에만 붙는다. 스크립트는 파일 · 설정에 아무것도 쓰지 않는다(임시 출력은 메모리) (← 검증 세션)

## 불변 규칙

- 실패 · 변경 남음 · 머리 바뀜 · 명령 없음이면 gh를 부르지 않는다 (← 맥락)
- 상태 설명에 폴더 이름 · 레포 경로 · 명령 출력을 넣지 않는다 (← 맥락)
- context는 `local-test`, state는 `success`만 쓴다. 실패 상태를 올리지 않는다(올리지 않는 것이 실패 신호다) (← 상세 설계)
- 종료 코드: 0 올렸다 · 1 안 올렸다 · 3 PR CI가 있어 건너뛰었다 (← 상세 설계)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/scripts/local_verify.py` | 새로 만든다. 설계서 「10. 상세 설계」 1~11 | 상세 설계 |
| `scripts/local-verify.sh` | 껍데기로 바꾼다 | 상세 설계 |
| `plugins/claude-harness/skills/pr-write/SKILL.md` | 2.5단계 · 4.6단계 한 줄 | 상세 설계 |
| `hooks/tests/plugin-local-verify.sh` | 새 테스트(AC-1~8) | 테스트 계획 |
| `hooks/tests/local-verify.sh` | 껍데기용으로 고친다(AC-9) | 테스트 계획 |
| `hooks/test-map.tsv` | 고치지 않는다. `plugins/claude-harness/scripts/*` · `scripts/*`가 `{mentions}`로 두 테스트를 고른다 | 검증 세션 |

## 요청 하나 따라가기

dotfiles 같은 레포(단일 앱, lint · test · `$step.test` 있음, 워크플로 없음)에서 `pr-write`가 push 뒤 부른다 → PR CI 없음 → 트리 깨끗 → 기준 브랜치 `main`, 시작점 = `merge-base HEAD origin/main` → `[.] lint` 통과 → `[.] test`는 `$step.test`의 `{since}`를 시작점으로 바꿔 통과 → 머리 그대로 → `local-test` success, 설명 「로컬 검증 통과 · lint·test · 앱 1개 · 바뀐 부분(abc1234 이후)」 → 종료 0 → `pr-write`가 「모델이 검증한 것」에 한 줄 (← 검증 세션)

## 테스트 전략

- 임시 레포 · 가짜 gh(인자 기록)로 돈다. 진짜 GitHub · 진짜 하네스 테스트는 부르지 않는다 (← 테스트 계획)
- 새 테스트는 「필요한 테스트」 (마) 실패를 통과로 판정하는 문제에 맞는 것만 쓴다 (← 테스트 계획)
- 실제 환경 step: 설치본과 같은 꼴(플러그인 폴더 밖 임시 레포)에서 가짜 gh로 한 번 · 이 트랙 브랜치에서 진짜 gh로 한 번 (← 테스트 계획)

## 배포와 롤백

- 배포: 머지 → 다음 릴리스(사용자 승인 뒤)에서 설치 레포에 퍼진다. 하네스 레포 껍데기는 머지 즉시 바뀐다 (← 배포와 롤백)
- 롤백: PR을 되돌린다. 올린 상태는 그 커밋에만 붙어 있어 지울 일이 없다 (← 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 스크립트 언어 Python: 바꾸기 싸다(파일 하나). 주체: 트랙이 정함(ADR-026) (← 고른 안과 버린 안)

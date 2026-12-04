# ARCHITECTURE — local-ci

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(설계서 최종본, 사용자 승인 2026-12-04, dbcc4aa). 줄 번호는 91432c9 기준이다.
> 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다.

## 개요

- 바뀌는 것은 개발 쪽뿐이다: 워크플로 · `scripts/` · `hooks/tests/` · `README.md` · 레포 `CLAUDE.md` · 결정 기록. 플러그인(`plugins/claude-harness/`) 파일은 바뀌지 않는다 (← 전체 구조)
- 의존 방향은 그대로다. 개발 쪽 스크립트가 개발 쪽 테스트(`hooks/test.sh`)와 `gh`를 부른다. 플러그인은 개발 쪽을 부르지 않는다 (← 검증 세션)
- phase는 `local-ci` 하나다(PRD 하나 = phase 하나). 나눔 모드라 검증 세션이 테스트 · 판정 · 문서를, 구현 세션이 구현을 맡는다 (← 검증 세션)

## 계층 배치

```mermaid
flowchart TB
  subgraph dev[개발 쪽]
    LV[scripts/local-verify.sh<br/>새로 만듦]:::changed
    RS[scripts/release.sh<br/>CI 단계 → 로컬 전체 테스트]:::changed
    TS[hooks/test.sh · test-map.tsv<br/>그대로]
    WF[.github/workflows<br/>ci.yml 지움 · full.yml 주석]:::changed
  end
  subgraph plugin[플러그인]
    PM[hooks/lib/pr_merge_ok.py<br/>그대로]
  end
  GH[(GitHub<br/>커밋 상태 · PR)]
  LV --> TS
  RS --> TS
  LV -- 커밋 상태 올림 --> GH
  PM -- statusCheckRollup 읽음 --> GH
  classDef changed stroke-width:3px
```

- `scripts/local-verify.sh`: PR 전 평소 검증을 돌리고, 통과했을 때만 머리 커밋에 `local-test` 커밋 상태를 올린다 (← 전체 구조)
- `scripts/release.sh`: 사전 확인 안의 CI 발동 · 대기를 로컬 전체 테스트로 바꾼다. 「로컬 main = 원격 main」 확인은 그대로다 (← 맥락)
- `.github/workflows/`: `ci.yml`을 지운다. `full.yml`은 수동 발동만 남기고 주석을 새 흐름에 맞춘다 (← 고른 안과 버린 안)
- `pr_merge_ok.py`: 바꾸지 않는다. 이미 `StatusContext`를 읽는다(`plugins/claude-harness/hooks/lib/pr_merge_ok.py:115-121`) (← 맥락)

## 데이터 흐름

```mermaid
sequenceDiagram
  participant T as 트랙
  participant LV as local-verify.sh
  participant TS as hooks/test.sh
  participant GH as GitHub
  participant PM as 머지 확인 훅
  T->>LV: 브랜치 push 뒤 실행
  LV->>LV: 트리가 깨끗한가 · 머리 sha 기억
  LV->>TS: --since (merge-base HEAD origin/main)
  TS-->>LV: 종료 코드 · 「통과 N · 실패 M」
  LV->>LV: 머리 sha · 트리가 그대로인가
  LV->>GH: POST statuses/<머리 sha> state=success context=local-test
  T->>GH: PR 생성(버전 PR이면 출력 끝을 본문에)
  PM->>GH: pr view --json statusCheckRollup
  GH-->>PM: StatusContext local-test SUCCESS
```

- 검증이 실패하거나, 트리에 변경이 남았거나, 검증 중 머리 sha가 바뀌면 커밋 상태를 올리지 않는다 (← 상황별 동작)

## 경계 · 의존 방향

- 커밋 상태를 올리는 곳은 `scripts/local-verify.sh` 하나다. 다른 스크립트 · 훅은 커밋 상태를 쓰지 않는다 (← 검증 세션)
- 머지 확인 훅은 체크를 읽기만 한다. 체크 이름(`local-test`)을 알지 않는다. 체크가 몇 개든 전부 `SUCCESS`인지만 본다 (← 맥락)

## 상태 관리 규약

- `local-test` 체크는 커밋 하나에 붙는다. 커밋을 더 올리면 새 머리 커밋에는 체크가 없다. 지울 일이 없다 (← 트레이드오프)
- 스크립트는 파일을 남기지 않는다. 테스트 출력은 임시 파일에 받고 끝나면 지운다 (← 검증 세션)

## 불변 규칙

- 평소 검증이 실패하면 커밋 상태를 올리지 않는다 (← 상황별 동작)
- 커밋 안 된 변경이 있으면 테스트를 돌리지 않는다. 검증한 내용과 커밋이 달라지기 때문이다 (← 상황별 동작)
- 릴리스 스크립트는 로컬 전체 테스트가 실패하면 계정 전환 · push 전에 멈춘다 (← 상황별 동작)
- 커밋 상태 설명에 사람 이름 · 홈 경로를 넣지 않는다 (← 우리 칸)
- 머지 확인 훅 코드와 플러그인 글은 바꾸지 않는다 (← 목표와 비목표)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `scripts/local-verify.sh` | 새로 만든다. 깨끗한 트리 확인 → 평소 검증 → 머리 sha 재확인 → 커밋 상태 올림 → 출력 끝 표시 | 전체 구조 |
| `hooks/tests/local-verify.sh` | 새 테스트(AC-1 · AC-2 · AC-3). 임시 레포 · 가짜 `hooks/test.sh` · 가짜 `gh` | 테스트 계획 |
| `scripts/release.sh` | `:52-84`의 CI 발동 · 대기를 로컬 `bash hooks/test.sh`로 바꾼다. `--dry-run`은 테스트를 돌리지 않는다. 요약 줄의 「CI full 통과」를 전체 테스트 결과로 바꾼다 | 고른 안과 버린 안 |
| `hooks/tests/release-full-ci.sh` → `hooks/tests/release-local-full.sh` | 이름을 바꾸고 AC-4로 다시 쓴다(가짜 전체 테스트 실패 → 멈춤 · 계정 전환 없음) | 테스트 계획 |
| `.github/workflows/ci.yml` | `git rm`으로 지운다 | 고른 안과 버린 안 |
| `.github/workflows/full.yml` | 머리 주석만 고친다(사람이 원할 때만 발동, 릴리스는 발동하지 않음) | 고른 안과 버린 안 |
| `README.md` | CI 배지(`:8`)를 뺀다. `:45`의 「CI」를 로컬 검증으로, 관리자용(`:160,165`)을 새 흐름으로 고치고 `local-verify.sh` 줄을 더한다 | 맥락 |
| `CLAUDE.md` | 검증 절을 설계서 9칸 4번 초안대로 고친다 | 고른 안과 버린 안 |
| `hooks/test.sh` · `hooks/tests/source-syntax-error.sh` | 반복문이 source 전에 지금 도는 bash로 `-n` 검사를 한다. 문법 오류 · 읽기 실패면 그 파일을 실패로 센다. 새 회귀 테스트(AC-7) | PRD 결정 `source-fail-counts` |
| `docs/local-ci-2026-12-04/ADR.md` · 옛 ADR 세 곳 머리 | ADR-034를 쓰고, ADR-026 · ADR-028 · ADR-030 머리에 「갱신:」 한 줄씩 단다 | 열린 질문과 누가 정하나 |

## 요청 하나 따라가기

- 트랙이 PR 브랜치 `feat/x`를 push하고 `bash scripts/local-verify.sh`를 돌린다 → 트리가 깨끗하다 → 머리 sha `abc1234`를 기억한다 → `git merge-base HEAD origin/main`을 브랜치 시작점으로 `bash hooks/test.sh --since <시작점>`이 돈다 → 마지막 줄이 「통과 12 · 실패 0」이고 종료 0이다 → 머리 sha가 그대로 `abc1234`이고 트리가 깨끗하다 → `gh api -X POST repos/{owner}/{repo}/statuses/abc1234 -f state=success -f context=local-test -f description=…`가 성공한다 → 출력 끝을 보인다 → 트랙이 PR을 만든다 → 머지 확인 훅이 `statusCheckRollup`에서 `local-test` `SUCCESS` 하나를 읽고 세 번째 조건을 통과시킨다 (← 상황별 동작)

## 테스트 전략

- 새 테스트는 「필요한 테스트」(`docs/test-trim-2026-11-30/ADR.md`) 기준 (마) 「실패를 통과로 판정하는 문제(머지 조건 · 릴리스)」에 맞는 것만 쓴다 (← 테스트 계획)
- 테스트는 임시 레포에서 가짜 `hooks/test.sh`와 가짜 `gh`로 돈다. 진짜 GitHub과 진짜 테스트는 부르지 않는다. macOS 기본 `/bin/bash` 3.2로 돌린다(`.claude/rules/non-obvious-patterns.md`의 `$(...)` 안 `case` 금지) (← 검증 세션)
- 머지 확인 훅이 `StatusContext`를 통과로 읽는 것은 기존 테스트(`hooks/test.sh:162`)가 덮는다. 새로 더하지 않는다 (← 맥락)
- 실제 GitHub에서 체크가 붙는지(AC-6)와 워크플로 트리거(AC-5)는 테스트 파일이 아니라 구현 뒤 실측이다 (← 테스트 계획)

## 배포와 롤백

- 배포 순서: 이 PR이 main에 들어가면 그 뒤 PR부터 PR CI가 돌지 않는다. 그 PR부터 트랙은 `local-verify.sh`로 체크를 올려야 머지 확인 훅을 통과한다. 이 PR 자신은 규칙 파일(`CLAUDE.md`)이 바뀌어 머지 확인 훅이 늘 확인 창으로 보낸다. 사람이 머지한다 (← 검증 세션)
- 이 PR이 들어가기 전에 열린 PR은 머지 확인 훅이 「CI 체크가 없다」로 막을 수 있다. 그 PR 브랜치에서 `local-verify.sh`를 돌리면 된다(스크립트가 main에 들어간 뒤 브랜치를 main에 맞춘 경우) (← 검증 세션)
- 되돌리기: 이 PR의 squash 커밋을 되돌리면 `ci.yml`과 릴리스 스크립트의 CI 단계가 돌아온다. 이미 올린 `local-test` 체크는 남지만 해가 없다(머지 확인 훅은 전부 `SUCCESS`인지만 본다) (← 검증 세션)

## ADR 문턱을 못 넘은 기술 결정

- `local-verify.sh`의 브랜치 시작점은 `git merge-base HEAD origin/main`이다. 스크립트는 `git fetch`를 하지 않는다. 로컬 `origin/main`이 낡으면 시작점이 더 앞이 되어 더 많이 돈다(놓치는 쪽이 아니다). 결정 주체: 트랙(ADR-026) (← 검증 세션)
- 커밋 상태 설명은 「평소 검증 --since <시작점 7자> · 통과 N · 실패 0」 꼴이다. GitHub 설명 글자 상한(140자) 안이다. 결정 주체: 트랙(ADR-026) (← 검증 세션)
- 출력 끝은 테스트 출력의 마지막 10줄이다. 버전 PR 본문에 그대로 붙인다. 결정 주체: 트랙(ADR-026) (← 검증 세션)
- 릴리스 스크립트의 `--dry-run`은 테스트를 돌리지 않는다. 지금 `--dry-run`이 CI를 발동하지 않는 것과 같게 둔다. 결정 주체: 트랙(ADR-026) (← 고른 안과 버린 안)
- `release.sh` 테스트 파일 이름을 `release-local-full.sh`로 바꾼다. 옛 이름이 CI를 가리켜 읽는 사람을 헷갈리게 한다. 옛 문서 속 옛 이름(`release-full-ci#1` 등)은 그 시점 기록이라 고치지 않는다. 결정 주체: 트랙(ADR-026) (← 검증 세션)

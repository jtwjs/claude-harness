# ARCHITECTURE — rot

> 원문은 같은 폴더 `DESIGN-DOC.md`다. 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다.

## 개요

플러그인의 sdd에 복사 스크립트 하나와 마무리 걸음 하나를 더한다. 개발 쪽은 PR 직전 검증에 검사 하나를 더하고 루트를 비운다. 의존 방향(개발 쪽 → 플러그인)은 그대로다. 루트 `CLAUDE.md` 「구조」 절을 따른다. (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  subgraph 플러그인
    SH[sdd/references/ship.md 바뀜]:::chg
    PA[sdd/scripts/phases_archive.py 새로]:::new
    LVP[scripts/local_verify.py 그대로]
  end
  subgraph 개발 쪽
    LV[scripts/local-verify.sh 바뀜]:::chg
    PH[phases/ 지움]:::del
    BL[docs/BACKLOG.md 옮김]:::chg
  end
  subgraph harness-studio
    SE[seat/seat.py 바뀜]:::chg
    MC[docs/metric-candidates.md 새로]:::new
  end
  SH --> PA --> HD[(데이터 폴더)]
  LV --> LVP
  classDef new fill:#dfd
  classDef chg fill:#ffd
  classDef del fill:#fdd
```

- 플러그인: 복사와 마무리 순서를 맡는다. 모든 레포의 sdd에 걸린다 (← 10. 상세 설계)
- 개발 쪽: main에 묶음이 다시 들어오는 것을 이 레포에서만 막는다 (← 4. 고른 안과 버린 안)
- harness-studio: 화면 표시와 지표 후보를 맡는다. 하네스 코드를 부르지 않는다 (← 10. 상세 설계)

## 데이터 흐름

```mermaid
flowchart LR
  IDX[phases/묶음/index.json] -- 검사 · 바이트 복사 --> H[(데이터 폴더<br/>phases/레포/묶음.json)]:::chg
  IDX -- git rm 커밋 --> X[브랜치 이력에만 남음]
  X -- 생겼다 지워짐 --> B[상태판 「마무리」]:::chg
  classDef chg fill:#ffd
```

## 경계 · 의존 방향

- 플러그인은 개발 쪽 파일을 부르지 않는다. 남은 묶음 검사는 개발 쪽 껍데기에 둔다 (← 4. 고른 안과 버린 안)
- 복사 스크립트는 복사만 한다. 지우기는 사람이 커밋으로 볼 수 있게 git 명령으로 따로 한다 (← 10. 상세 설계)

## 상태 관리 규약

- 작업 중 상태의 정본은 지금처럼 `phases/{task}/index.json`이다. 데이터 폴더의 파일은 끝난 뒤의 사본이고, 흐름이 그것을 읽어 판단하지 않는다 (← 3. 전체 구조)

## 불변 규칙

- 복사가 종료 0이 아니면 지우지 않는다 (← 8. 상황별 동작)
- 다른 작업의 파일을 덮어쓰지 않는다. 같은 작업인지는 `docs` 값으로 가른다 (← 8. 상황별 동작)
- 하나라도 검사에 걸리면 아무 파일도 쓰지 않는다 (← 10. 상세 설계)
- 문법 검사에는 `phases/` 검사를 넣지 않는다. step 판정이 매번 실패한다 (← 7. 대안 비교)
- 상태판은 읽을 묶음이 있으면 지금과 똑같이 보인다 (← 10. 상세 설계)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/sdd/scripts/phases_archive.py` | 새로. 묶음의 `index.json`을 데이터 폴더로 복사 | 10. 상세 설계 |
| `plugins/claude-harness/skills/sdd/references/ship.md` · `skills/sdd/SKILL.md` | 마무리에 복사 · 지우는 커밋 걸음 | 10. 상세 설계 |
| `plugins/claude-harness/skills/sdd-plan/SKILL.md` | 계획 커밋에 묶음을 넣고 마무리 때 지운다는 한 줄 | 10. 상세 설계 |
| `scripts/local-verify.sh` | 남은 묶음 검사 | 10. 상세 설계 |
| `phases/**`(63묶음) | 지운다 | 10. 상세 설계 |
| `BACKLOG.md` → `docs/BACKLOG.md` | 옮기고 지표 7행을 뺀다 | 10. 상세 설계 |
| `.claude/observations.md` | 지표 2행을 빼고 닫힌 행의 장치를 고친다(검증 세션) | 10. 상세 설계 |
| `README.md` | 구조 줄 | 6. 목표와 비목표 |
| harness-studio `docs/metric-candidates.md` | 새로. 지표 후보 9행 | 10. 상세 설계 |
| harness-studio `seat/seat.py` | 「마무리」 표시 | 10. 상세 설계 |

## 요청 하나 따라가기

트랙 `rot`이 마무리한다: `phases_archive.py rot` → git 공용 폴더에서 레포 이름 `claude-harness`를 얻는다 → `phases/rot/index.json`이 읽히는지, 같은 이름의 다른 작업이 없는지 본다 → `phases/claude-harness/rot.json`으로 쓰고 바이트를 비교한다 → 종료 0 → `git rm -r phases/rot` 커밋 → push → `local-verify.sh`가 `git ls-files phases` 0줄을 보고 문법 검사로 넘어간다 → `local-test`가 붙는다. (← 검증 세션)

## 테스트 전략

- 이 레포에 테스트를 두지 않는다(ADR-072). 수용 조건은 측정 step에서 임시 복제본과 임시 데이터 폴더로 돌려 출력으로 남긴다 (← 테스트 계획)

## 배포와 롤백

- 배포: 두 PR은 서로 기대지 않는다. 다른 레포에는 다음 릴리스부터 걸린다 (← 12. 배포와 롤백)
- 롤백: `git checkout 17758c53 -- phases`로 옛 묶음을 되살린다. 흐름은 PR을 되돌린다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 레포 이름을 `index.json`의 `project` 값이 아니라 git 공용 폴더에서 얻는다: `project`는 모델이 적는 글이라 worktree 이름이 들어갈 수 있다. 결정 주체: 검증 세션(AI) (← 10. 상세 설계)
- 데이터 폴더를 바꾸는 환경 변수 `CLAUDE_HARNESS_DATA`: 진짜 폴더를 안 건드리고 돌려 보기 위해서다. 결정 주체: 검증 세션(AI) (← 10. 상세 설계)

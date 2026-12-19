# ARCHITECTURE — dcs

> 원문은 같은 폴더 `DESIGN-DOC.md`다. 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다.

## 개요

플러그인의 글과 템플릿이 가리키는 문서 자리를 바꾼다. 새 실행 코드는 없다. 의존 방향(개발 쪽 → 플러그인)은 그대로다. (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  subgraph 플러그인
    T[templates<br/>규칙 둘 · 용어집 · 설정 칸]:::chg
    F[sdd 글<br/>세트 자리 · 마무리 순서]:::chg
    C[init · doctor · score]:::chg
    G[harness-gaps · conductor]:::chg
  end
  subgraph 프로젝트
    S[docs/system]:::new
    L[docs/plans]:::new
  end
  C -- 깔고 점검 --> T
  T --> S
  F -- 쓰고 지움 --> L
  F -- 고침 --> S
  G -- 문턱을 읽음 --> T
  classDef new fill:#dfd
  classDef chg fill:#ffd
```

- 템플릿: 프로젝트에 깔릴 규칙의 정본이다 (← 시스템 문서 작성 규범 · 승격 기준)
- sdd 글: 세트를 만들고, 확인하고, 지우는 순서를 맡는다 (← 마무리 순서)
- 설치 · 점검 · 채점: 새 자리를 깔고 본다. 점검은 보고만 한다 (← 설치 · 업그레이드 · 점검)
- 지휘 글: 번호 발급과, 세트의 PR 번호 · 커밋 · 경로를 허브에 전하는 일을 맡는다 (← 기록 창고 설정)

## 데이터 흐름

```mermaid
flowchart LR
  W[세트가 든 커밋] --> P[PR 본문<br/>폴더 이름 · sha · 이유]
  P --> Q{원격 PR에<br/>세트가 있나}:::chg
  Q -- 있음 --> D[지우는 커밋]:::chg
  Q -- 없음 --> N[알리고 멈춤]
  D --> R[마무리 보고]:::chg
  R -. 창고가 hub면 지휘가 .-> H[(허브)]
  classDef chg fill:#ffd
```

## 경계 · 의존 방향

- 플러그인 글은 이 레포의 `docs/`를 정본으로 부르지 않는다. 설치본에는 그 파일이 없다 (← 이 레포에서 하는 일)
- 커밋되는 설정에는 창고의 종류만 적는다. 실제 자리는 사용자 설정에서 읽는다 (← 기록 창고 설정)
- 트랙은 PR 번호 · sha · 경로 보고까지 한다. 허브에 쓰는 것은 트랙 밖이다 (← 마무리 순서)

## 상태 관리 규약

- 세트 자리는 `phases/{task}/index.json`의 `docs` 값이 정본이다. 업데이트 전에 시작한 작업은 그 값대로 옛 자리에서 끝낸다 (← 설치 · 업그레이드 · 점검)
- 승격 횟수의 정본은 `.claude/observations.md`, 문턱의 정본은 `promotion.md`다 (← 승격 기준)

## 불변 규칙

- 원격 PR에서 세트를 확인하지 못하면 지우지 않는다 (← 마무리 순서)
- 세트를 지운 뒤에는 강제 push를 하지 않는다 (← 마무리 순서)
- 업그레이드는 옛 문서를 지우거나 옮기지 않는다 (← 설치 · 업그레이드 · 점검)
- 번호를 하나도 못 찾으면 001을 내지 않고 묻는다 (← 기록 창고 설정)
- 다른 기준의 숫자 3(리뷰 3회차 · 수정 3번 실패 · 유료 실측 3회)은 고치지 않는다 (← 승격 기준)

## 코드 지도

파일마다 바꿀 것은 설계서 「플러그인 파일별로 바꿀 것」 · 「이 레포에서 하는 일」 · 「10. 상세 설계」의 표가 정본이다. 여기에는 묶음만 적는다.

| 묶음 | 파일 | 출처 |
|---|---|---|
| 템플릿 | `plugins/claude-harness/templates/` | 플러그인 파일별로 바꿀 것 |
| sdd 글 | `skills/{sdd,sdd-plan,sdd-review,pr-write,design-brief,design-critique,how}/` · `agents/test-writer.md` | 플러그인 파일별로 바꿀 것 · 10. 상세 설계 |
| 설치 · 점검 · 채점 | `skills/{harness-init,harness-doctor,harness-score}/` | 설치 · 업그레이드 · 점검 |
| 반복 세기 · 지휘 | `skills/{harness-gaps,conductor}/` · `docs/principles/build-the-lever.md` | 승격 기준 · 기록 창고 설정 |
| 사실 옮기기 | `evals/` · `scripts/eval-tally.py` · `skills/explain/` · `hooks/lib/ledger.py` · `hooks/hypothesis-gate.sh` · `skills/harness-gaps/scripts/` | 이 레포에서 하는 일 |
| 이 레포 글 | `README.md` · `CLAUDE.md` · `.claude/` · `dotfiles/` · `docs/*.md` · 버전 파일 | 이 레포에서 하는 일 |

## 요청 하나 따라가기

창고가 없는 프로젝트에서 쿠폰 만료 작업을 끝낸다: 회고를 `docs/plans/coupon-expiry-<날짜>/RETRO.md`에 쓴다 → 만료 상태 전이가 네 조건에 걸려 `docs/system/coupon.md`를 고친다 → push하고 PR을 만든다 → `refs/pull/<번호>/head`에서 세트 파일이 나오는지 본다 → 세트를 지우는 커밋을 push한다 → 보고에 PR 번호 · sha · 경로를 적는다. (← 마무리 순서)

## 테스트 전략

- 새 테스트 파일은 만들지 않는다. step 판정은 `scripts/syntax-check.sh`와 step마다 정한 찾기 명령이다 (← 테스트 계획)
- AC-1~6은 명령과 임시 레포로 본다. 에이전트가 글대로 하는지는 5단계 뒤 전체 확인으로 미룬다 (← 테스트 계획)

## 배포와 롤백

- 배포: PR 1 → 릴리스 → 허브 확인 → PR 2 (← 12. 배포와 롤백)
- 롤백: 틀은 PR 1을, 지운 글은 PR 2를 되돌린다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 허브 목록은 `dcs-hub` 묶음으로 나눠 동시에 돌린다: 파일이 안 겹치고 읽을 원문이 많다. 결정 주체: 검증 세션(AI) (← 10. 상세 설계)
- PR 2는 묶음 없이 검증 세션이 만든다: 지우는 커밋 하나뿐이다. 결정 주체: 검증 세션(AI) (← 10. 상세 설계)

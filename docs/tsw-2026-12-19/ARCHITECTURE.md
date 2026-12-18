# ARCHITECTURE — tsw

> 원문은 같은 폴더 `DESIGN-DOC.md`다. 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다.

## 개요

개발 쪽(하네스 레포)의 테스트 장치 `hooks/`를 지우고 문법 검사 스크립트 하나로 바꾼다. 플러그인 쪽은 머지 가드 하나만 바뀐다: 레포 설정 키로 리뷰 체크 조건을 뺄 수 있다. 구조의 층과 의존 방향(개발 쪽 → 플러그인)은 그대로다. 루트 `CLAUDE.md` 「구조」 절을 따른다. (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  subgraph 개발 쪽
    SC[scripts/syntax-check.sh 새로]:::new
    RL[scripts/release.sh 바뀜]:::chg
    LV[scripts/local-verify.sh 그대로]
    H[hooks/ 지움]:::del
  end
  subgraph 플러그인
    PM[hooks/lib/pr_merge_ok.py 바뀜]:::chg
    TP[skills/sdd/scripts/tests_pass.py 그대로]
    LVP[scripts/local_verify.py 그대로]
  end
  CFG[.claude/harness.json 바뀜]:::chg
  LV --> LVP --> CFG
  TP --> CFG
  CFG -- verify.test --> SC
  RL --> SC
  classDef new fill:#dfd
  classDef chg fill:#ffd
  classDef del fill:#fdd
```

- 개발 쪽: 문법 검사 스크립트가 `verify.test`가 된다. 판정 스크립트 · 로컬 검증 · 릴리스가 그것을 부른다 (← 10. 상세 설계)
- 플러그인: 머지 가드가 PR 기준 브랜치의 `.claude/harness.json`을 `gh api`로 읽는다. 플러그인은 개발 쪽 파일을 부르지 않는다 (← 10. 상세 설계)

## 데이터 흐름

```mermaid
flowchart LR
  CMD[gh pr merge N] --> BDB[block-dangerous-bash.sh]
  BDB --> PM[pr_merge_ok.py]
  PM -- gh pr view +baseRefName --> PR[(PR)]
  PM -- gh api contents?ref=base --> CFG[(기준 브랜치 harness.json)]
  CFG -- requireReviewCheck == false --> SKIP[리뷰 체크 두 줄 건너뜀]:::chg
  CFG -- 그 밖 · 못 읽음 --> KEEP[지금처럼 리뷰 체크]
  classDef chg fill:#ffd
```

## 경계 · 의존 방향

- 개발 쪽 → 플러그인 방향만 있다. 문법 검사 스크립트는 개발 쪽에 둔다(`scripts/`) (← 검증 세션)
- 머지 가드는 작업 폴더의 설정을 읽지 않는다. 기준 브랜치에 머지된 설정만 읽는다 (← 9. 열린 질문)

## 상태 관리 규약

- 새 상태 없음. 설정 키 하나(`review.requireReviewCheck`, 불리언, 없으면 `true`로 본다) (← 10. 상세 설계)

## 불변 규칙

- 머지 가드는 키를 읽지 못하면(시간 초과 · 404 · JSON 오류 · 키 없음 · `false`가 아닌 값) 리뷰 체크를 본다. 놓치는 쪽으로 실패하지 않는다 (← 10. 상세 설계)
- 리뷰 체크(`code-review` 커밋 상태)는 키와 상관없이 CI 체크로 세지 않는다 (← 10. 상세 설계)
- 머지 가드의 나머지 세 조건(규칙 파일 변경 0 · Risk Score 30 이하 · CI 체크 전부 통과)은 바뀌지 않는다 (← 8. 상황별 동작)
- `kits/` 안 파일은 지우지 않는다 (← 제약)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `scripts/syntax-check.sh` | 새로. 레포 추적 파일 중 `*.sh` · `*.py` · `*.json`(`kits/` 제외)을 `bash -n` · 파이썬 `ast.parse` · `json.load`로 본다. 실패한 파일 이름을 내고 종료 1 | 10. 상세 설계 |
| `scripts/release.sh` | 전체 테스트 단계를 문법 검사로 | 10. 상세 설계 |
| `hooks/**` · `.github/workflows/full.yml` | 지운다 | 10. 상세 설계 |
| `plugins/claude-harness/hooks/lib/pr_merge_ok.py` | 기준 브랜치 설정을 읽어 리뷰 체크 조건을 뺄지 정한다 | 10. 상세 설계 |
| `plugins/claude-harness/hooks/block-dangerous-bash.sh` | 머지 가드 주석에 키 한 구절 | 10. 상세 설계 |
| `plugins/claude-harness/skills/conductor/SKILL.md` · `conductor/references/decisions.md` · `templates/.claude/references/track-brief.md` | 머지 조건 글에 키 한 구절 | 10. 상세 설계 |
| `plugins/claude-harness/templates/.claude/harness.json` | `review` 칸 `$comment`에 키 설명 | 10. 상세 설계 |
| `.claude/harness.json` · `CLAUDE.md` | 규칙 diff(검증 세션이 고친다) | 10. 상세 설계 |
| `README.md` | 테스트 명령 줄을 문법 검사로 | 10. 상세 설계 |
| `docs/…/ADR.md`(030 · 025 · 028 · 070 · 037 · 044 · 026) | 갱신 줄(검증 세션) | 10. 상세 설계 |

## 요청 하나 따라가기

트랙이 이 레포 PR 12를 머지한다: `gh pr merge 12 -R o/r --squash --match-head-commit <sha>` → 위험 명령 훅이 머지 가드를 부른다 → 머지 가드가 PR을 읽어 `baseRefName=main`을 얻는다 → `gh api repos/o/r/contents/.claude/harness.json?ref=main`의 `content`를 base64로 풀어 JSON으로 읽는다 → `review.requireReviewCheck`가 `false`면 리뷰 체크 두 줄을 건너뛰고 CI 체크(`local-test`)만 본다 → 조건을 다 채우면 종료 0으로 머지가 확인 없이 지나간다. (← 검증 세션)

## 테스트 전략

- 이 레포에 테스트를 두지 않는다(ADR-072). 수용 조건은 측정 step에서 실제 명령과 가짜 `gh`(스크래치 폴더의 `PATH` 앞자리)로 한 번씩 돌려 출력으로 남긴다 (← 테스트 계획)

## 배포와 롤백

- 배포: 이 PR 머지 → 다음 릴리스에서 플러그인 버전과 함께 머지 가드가 깔린다. 키는 이 PR이 main에 들어간 뒤부터 이 레포에서 효력이 있다 (← 검증 세션)
- 롤백: 테스트는 `git checkout <ADR-072의 sha> -- hooks .github/workflows/full.yml`로 되살린다. 머지 가드는 이 PR의 그 파일 변경을 되돌리면 지금과 같다. 키를 지우기만 해도 이 레포는 다시 네 조건이다 (← 검증 세션)

## ADR 문턱을 못 넘은 기술 결정

- 문법 검사 스크립트 자리 `scripts/syntax-check.sh`: 개발 쪽이라 `scripts/`. 결정 주체: 검증 세션(AI) (← 검증 세션)
- 키 이름 `review.requireReviewCheck`: 기존 `review` 칸 아래. 결정 주체: 검증 세션(AI) (← 검증 세션)

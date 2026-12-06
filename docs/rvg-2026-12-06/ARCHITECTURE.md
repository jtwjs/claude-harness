# ARCHITECTURE — 리뷰 결과 머지 가드 (rvg)

> 원문은 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)다. 경로는 `plugins/claude-harness/` 기준이고 줄 번호는 d57b6f5 기준이다.

## 개요

- 리뷰 결과를 쓰는 자리(끝 훅)와 읽는 자리(머지 판정기)를 GitHub 커밋 상태 `code-review` 하나로 잇는다. 트랙 세션은 둘 사이에 끼지 않는다 (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  A[agents/code-reviewer.md<br/>보고 + 지적 번호 + 결과 줄 · 바뀜] --> B[hooks/lib/review_status.py<br/>끝 훅 · 새로 생김]
  B --> L[(공용 git 폴더 안 claude-review.json<br/>장부 · 새로 생김)]
  B --> G[GitHub 커밋 상태 code-review]
  G --> J[hooks/lib/pr_merge_ok.py<br/>조건 네 개 · 바뀜]
  J --> D[hooks/block-dangerous-bash.sh<br/>거절 · 확인 창 · 직접 올리기 막기 · 바뀜]
  R[hooks/hooks.json<br/>SubagentStop 한 줄 · 바뀜] -.등록.-> B
  L -.읽기.-> A
```

- 에이전트 글: 보고 꼴과 장부 읽기 절차를 정한다 (← 10. 상세 설계)
- 끝 훅: 보고에서 결과 줄 · 지적 번호를 뽑아 장부를 고치고 상태를 올린다. 장부를 쓰는 곳은 여기 하나다 (← 10. 상세 설계)
- 판정기: PR 응답의 체크 목록에서 `code-review`를 찾는다. gh 호출은 늘지 않는다 (← 10. 상세 설계)
- 위험 명령 훅: 판정기 결과를 자리에 따라 거절 · 확인 창으로 보낸다(ADR-042 그대로). `code-review` 상태를 직접 올리는 명령을 막는다 (← 10. 상세 설계)

## 데이터 흐름 — 요청 하나 따라가기

```mermaid
sequenceDiagram
  participant T as 트랙(메인 세션)
  participant R as code-reviewer
  participant H as 끝 훅
  participant G as GitHub
  T->>R: SCOPE · INTENT (push 뒤 PR 머리)
  R->>R: 장부의 남은 번호를 읽고 diff를 본다
  R-->>H: 보고 끝 REVIEW-RESULT <sha> resolved=…
  H->>H: 남은 = 앞 남은 − resolved + 새 번호, 장부 쓰기
  H->>G: statuses/<sha> context=code-review
  T->>G: 머지 명령 → 판정기가 체크 목록을 읽음
```

- 입력 하나: 결과 줄의 커밋이 PR 머리와 같고 남은 번호가 0이면 성공 상태가 그 커밋에 붙고, 머지가 통과한다. 그 뒤 커밋이 하나라도 올라오면 머리에 상태가 없어 판정기가 「리뷰 체크 없음」을 낸다 (← 8. 상황별 동작)

## 경계 · 의존 방향

- 끝 훅은 플러그인 안 파일만 쓴다. 개발 쪽 파일을 불러오지 않는다(레포 `CLAUDE.md` 「구조」) (← 검증 세션)
- 판정기와 끝 훅은 서로 부르지 않는다. 둘이 나누는 것은 상태 이름 `code-review`와 성공 · 실패 뜻뿐이다 (← 10. 상세 설계)

## 상태 관리 규약

- 장부는 worktree 공용 하나(`git rev-parse --git-common-dir` 아래 `claude-review.json`)이고 브랜치 이름으로 나눈다. 끝 훅만 쓴다 (← 10. 상세 설계)
- 상태는 커밋마다 붙는다. 새 커밋이면 다시 리뷰한다 (← 4. 고른 안과 버린 안)

## 불변 규칙

- 결과 줄 · 지적 번호가 없거나 꼴이 틀리면 성공 상태를 올리지 않는다(모르면 막는 쪽) (← 4. 고른 안과 버린 안)
- 판정기는 `code-review` 성공이 없으면 통과시키지 않는다. 지휘 자리에서는 확인 창, 트랙 쪽에서는 거절이다(ADR-042) (← 4. 고른 안과 버린 안)
- 상태 설명에는 개수만 쓴다. 지적 글 · 경로는 GitHub에 올리지 않는다 (← 11. 공통 관심사)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `hooks/lib/review_status.py` | 새로 만든다. 끝 훅 본체 | 10. 상세 설계 |
| `hooks/hooks.json` | `SubagentStop` 한 줄 더함(지휘 승인) | 9. 열린 질문 5 |
| `hooks/lib/pr_merge_ok.py` | 리뷰 체크 조건을 더함 | 10. 상세 설계 |
| `hooks/block-dangerous-bash.sh` | 머지 부분 옆에 직접 올리기 막기 | 10. 상세 설계 |
| `agents/code-reviewer.md` | 지적 번호 · 결과 줄 · 장부 읽기 | 10. 상세 설계 |
| `skills/sdd/SKILL.md` | 「③ REVIEW」 줄 | 10. 상세 설계 |
| `skills/pr-write/SKILL.md` | 4.6단계 심각도 · 머지 줄 | 10. 상세 설계 |
| 하네스 레포 `hooks/test.sh` · `hooks/tests/review-status.sh` · `hooks/test-map.tsv` | 테스트와 표 한 줄 | 테스트 계획 |

## 테스트 전략

- 판정기 · 직접 올리기 막기: 하네스 레포 `hooks/test.sh` 머지 절. 가짜 gh의 PR 응답에 `code-review` 상태를 넣거나 뺀다. 지금 통과 케이스는 `code-review` 성공 상태를 기본으로 갖게 고친다 (← 테스트 계획)
- 끝 훅: 새 `hooks/tests/review-status.sh`. 가린 기록 파일(넘김 도구 꼴 · 마지막 글 꼴)과 가짜 gh로 상태 인자와 장부를 본다 (← 테스트 계획)
- 실제 환경: 이 트랙 PR에서 리뷰 전 · 🟡 · 🟢를 판정기에 넣고, #197 · #198은 읽기만 한다 (← 테스트 계획)

## 배포와 롤백

- 다음 릴리스에 실린다. 갱신 전에 열린 PR은 PR 머리에서 `code-reviewer`를 한 번 불러야 자동 머지된다. 롤백은 커밋 되돌리기, 장부 파일은 남아도 무해하다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 끝 훅을 Python 하나로 쓴다(셸 껍데기 없음). 버린 안: 셸 훅 + lib 스크립트. 결정 주체: 트랙(ADR-026) (← 검증 세션)
- 장부를 worktree 공용(`--git-common-dir`)에 두고 브랜치 키로 나눈다. 버린 안: worktree마다(`--git-path`) — worktree를 지우거나 다른 worktree에서 다시 리뷰하면 앞 지적이 사라져 성공으로 샌다(리뷰 1회차 지적). 브랜치 키가 트랙을 가르므로 섞이지 않는다. 결정 주체: 트랙(ADR-026) (← 검증 세션)

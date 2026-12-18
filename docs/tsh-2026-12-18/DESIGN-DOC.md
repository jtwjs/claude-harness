# 테스트 대기 줄이기 설계 문서 (tsh)

> 트랙 `tsh` · 시작점 main fe60fe5(0.83.0) · 2026-12-18 · 쓴 쪽: 검증 세션. 상태: 2판(최종본). 「정할 것」 0개 — 1 · 2 · 3은 사용자(2026-12-18, 지휘 경유, AI 추천 수용), 4 · 5는 지휘(2026-12-18). 결정 기록 번호: ADR-070(지휘 발급). 테스트 거르기 결과 애매 4개(10개 이하)라 지휘 지시(2026-12-18 「애매가 10개 이하면 최종본을 쓰고 진행」)대로 최종본으로 쓴다.
>
> 이 레포는 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지식 저장소의 이름을 쓰지 않는다.

## 가설

- 가설: 표의 있던 줄을 고친 단계도 그 줄의 테스트만 돌리고, 같은 커밋의 두 번째 판정을 건너뛰고, 기준에 안 맞는 테스트를 지우면, 트랙 단계 판정 1회 시간이 전체 테스트 시간에서 고친 줄의 묶음 시간으로 준다
- 재는 법: 표 줄 하나를 고친 커밋(지난 트랙과 같은 꼴)에서 단계 판정 1회 시간과 전체 1회 시간을 고치기 전과 뒤에 같은 맥에서 잰다. 고치기 전(2026-12-18, 각 1회 잼): 전체 174.7초 · 586개 통과. 표 줄 하나를 고친 커밋의 단계 판정 177.1초(전부를 돌았다, 감사 에이전트가 파일을 읽는 동안 잼). 트랙 활동 중 테스트 대기 비율은 미측정: 지휘가 다음 하네스 트랙 기록으로 / 다음 트랙 머지 뒤
- 틀린 신호: 고친 뒤에도 표 줄 하나를 고친 단계 판정이 전체를 돈다. 또는 지운 테스트가 지키던 동작을 망가뜨렸는데 남은 테스트가 다 통과한다

## 간단히

### 1. 한 줄 요약

제안했다: 테스트 고르기가 표의 바뀐 줄(더함 · 고침 · 옮김)만 보고 그 줄의 묶음을 고르게 하고, 판정 스크립트가 같은 커밋에서 이미 통과한 판정을 다시 돌리지 않게 하고, 지금 테스트를 「필요한 테스트」 기준으로 다시 거른다.

### 2. 문제

- 지난 트랙은 테스트 표에서 식별자 검사 줄 하나에 테스트 파일 하나를 더했다. 그 뒤로 브랜치 시작점부터 표의 있던 줄이 바뀐 상태라, 단계 판정마다 전체 테스트(약 577개)가 돌았다. 13번, 약 40분(추정, 지휘 측정)
- 지휘 측정에서 트랙 활동 시간의 39.7%가 테스트 대기였다

### 맥락

- 넘겨받은 사실(지시문, 2026-12-18)
  - 사용자 결정: 할 일 넷(고친 줄만 · 같은 커밋 다시 안 돌림 · 다시 거르기 · 기준에 한 줄)을 이 트랙이 한다. 다시 묻지 않는다
  - 할 일 4의 줄: 보안 훅(위험 명령 막기 · 비밀값)에서는 리뷰가 찾은 우회 입력을 「비슷한 변형」으로 보지 않고 남긴다. 결정 주체: 사용자(AI 추천 수용), 2026-12-18
  - 멈출 조건: 보안 훅 테스트는 지우지 않는다. 지울지 애매한 테스트가 10개를 넘으면 목록을 지휘에 보고하고 멈춘다
  - 지난 트랙 설계서 「후속」 칸의 보안 훅 막힘 목록 12개는 후속 트랙의 입력이라 이 트랙이 지우지 않는다
  - 이 레포는 PR CI가 없다(하네스 레포 ADR-034). PR 직전 전체 1회는 로컬 검증 스크립트가 돈다
- 코드에서 확인한 사실
  - 단계 판정은 `tests_pass.py`가 `$step.test`(`bash hooks/test.sh --since {since}`)에 브랜치 시작점을 넣어 돌린다(`plugins/claude-harness/skills/sdd/scripts/tests_pass.py:71-76`). 통과 기록은 남기지 않아, 같은 커밋을 다시 판정하면 다시 돈다
  - 테스트 고르기 `hooks/test_pick.py`는 표 파일이 바뀌면 옛 표의 모든 줄(주석 · 빈 줄 포함)이 순서대로 남았는지 본다(`hooks/test_pick.py:51-72`). 하나라도 고치거나 지우거나 옮겼으면 `all`을 낸다(`:93-96`). 더하기만 했을 때만 더한 줄을 검사해 묶음을 더한다(`:147-167`)
  - 더한 줄이 `@`로 시작하면 전부다(`:151`). 앞 정의를 덮을 수 있어서다(하네스 레포 ADR-030 「표에 줄만 더했을 때」 2)
  - 표 머리 설명이 이 규칙을 적는다(`hooks/test-map.tsv:14-16`). 테스트 `hooks/tests/test-pick.sh:25-26`이 「있던 줄을 고치면 전부 고른다」를 본다
  - 표는 `hooks/test.sh` · `hooks/test-map.tsv` · `hooks/test_pick.py` · `plugin.json`이 바뀌면 전부를 고른다(`hooks/test-map.tsv:27-32`). 그래서 이 트랙의 단계 판정은 `test_pick.py`를 고친 뒤로 늘 전부를 돈다
  - 지난 트랙이 고친 줄: `plugins/claude-harness/hooks/lib/identifier_check.py` 줄의 묶음에 `tests/worktree-guard.sh`를 더했다(fe60fe5의 `hooks/test-map.tsv` diff)
  - 테스트 수: 전체 1회 출력에서 통과 586 · 실패 0(2026-12-18, 이 트랙). 그중 보안 훅 구역(본문 [2] · [2-b] · [2-c] · [2-e] · [7-c] · [7-d] · [10]과 identifier-check · worktree-guard · secret-scan · rm-recursive-force 파일)은 거르기에서 뺀다

### 3. 전체 구조

```mermaid
flowchart LR
  J[단계 판정<br/>tests_pass.py] -->|★ 같은 커밋 · 깨끗한 트리 ·<br/>같은 명령 · 앞서 통과| K[건너뜀<br/>「이미 통과」 한 줄]
  J -->|아니면| T[hooks/test.sh --since 시작점]
  T --> P[test_pick.py<br/>바뀐 파일 → 묶음]
  P -->|★ 표가 바뀌었으면| D[옛 표 · 새 표 줄 비교<br/>바뀐 줄의 묶음만]
  P --> R[고른 테스트만 돈다]
  R -->|통과| W[★ 통과 기록<br/>git 폴더 안]
  F[★ 테스트 거르기<br/>지울 목록 · 승인] -.-> R
```

★ = 이번에 바뀌는 칸.

### 4. 고른 안과 버린 안

- changed-rows-only(질문 1) — 옛 표와 새 표를 줄 단위로 비교해, 새 표에서 옛 표와 맞지 않는 줄(더함 · 고침 · 옮김)의 묶음을 고른다. 지운 줄은 고르지 않는다(지운 줄의 파일이 같이 바뀌고 그 묶음이 남지 않으면 전부, deleted-row-guard). 바뀐 줄 검사(탭 · 묶음 · 파일에 맞음 · 묶음 이름 · 빈 묶음)는 지금 더한 줄 검사를 그대로 쓴다. 이유: 지금 「더한 줄」 검사를 「바뀐 줄」로 넓히기만 해서 오타는 지금처럼 전부로 떨어지고, 지운 줄은 테스트 결과를 바꾸지 못한다. 버린 안: 지운 줄의 옛 묶음도 고르기(지운 테스트를 가리키면 오타로 걸려 전부가 돈다) · 묶음 차이만(옮김 · 여러 줄 고침에서 옛 줄과 새 줄 짝이 갈린다). 주체: 사용자(2026-12-18, 지휘 경유, AI 추천 수용)
- deleted-row-guard(질문 6, 새 맥락 리뷰 뒤) — 지운 줄 · 고치기 전 줄의 경로가 이번 diff에서 바뀐 파일에 맞고, 지금 표의 같은 경로 줄이 그 묶음을 다 품지 않으면 전부를 고른다. 테스트를 더하거나 줄을 옮기기만 했으면 지금처럼 고른다. 이유: changed-rows-only의 처음 근거(「지운 줄의 파일이 나중에 바뀌면 표에 없는 파일이라 전부가 돈다」)가 틀렸다. 다른 줄에도 맞는 파일은 그 줄의 묶음만 돌아, 표에서 보안 훅 테스트 줄을 지우고 그 훅을 고친 커밋이 그 테스트를 고르지 않았다(리뷰 재현). 버린 안: 늘 전부(처음 고른 안. 테스트를 더하며 그 줄의 파일도 고친 트랙이 단계마다 전부를 돈다, main 최근 `@`가 아닌 줄 고침 2건 중 1건) · 옛 줄의 묶음을 같이 고르기(옛 표의 `@` 정의까지 펼쳐야 한다) · 지금대로(놓치는 쪽으로 실패한다). 주체: 사용자(AI 추천 수용, 2026-12-18, 「늘 전부」를 고른 뒤 같은 날 좁힘). 고친 곳 리뷰가 `@` 줄에서 테스트를 빼는 같은 꼴을 찾아(`@hooks`에서 보안 훅 테스트를 빼고 그 묶음을 쓰는 파일을 고침) `@` 줄에도 적용했다. 주체: 사용자(A' 답의 적용, 지휘 판정)
- group-row-edit(질문 2) — `@` 묶음 줄을 고치면 그 묶음 전부를 고른다. 표에 같은 `@` 이름이 둘이면 전부, 묶음 안에 `{self}` · `{mentions}`가 있으면 전부. 이유: 표 머리 설명이 새 테스트 파일을 `@docs` · `@hooks`에 넣으라고 해서, 새 테스트를 더하는 흔한 단계가 `@` 줄을 고친다. 버린 안: 지금처럼 전부(그 단계마다 전부가 돈다). 주체: 사용자(2026-12-18, 지휘 경유, AI 추천 수용)
- same-commit-record(질문 3) — 판정 스크립트가 모든 명령이 통과한 판정을 git 폴더 안 기록 파일에 남긴다. 다음 판정에서 머리 커밋 · 명령 목록이 같고 트리가 깨끗하면 돌리지 않는다. 이유: 끝 기준이 「같은 커밋 두 번째 판정」이고, 기록은 모든 명령이 통과했을 때만 남아 실패를 통과로 바꿀 길이 좁다. 버린 안: 테스트 명령이 테스트 파일 단위로 기억(이 레포만 · 소유 경로 밖) · 둘 다. 주체: 사용자(2026-12-18, 지휘 경유, AI 추천 수용)
- trim-by-verifier(트랙) — 승인된 목록의 테스트는 검증 세션이 지운다. 지운 뒤 목록과 테스트 출력 이름을 스크립트로 맞추고, 새 맥락 리뷰가 그 대조를 다시 본다. 이유: 나눔 모드에서 테스트는 검증 세션 몫이라 테스트 무변경 판정에 예외를 두지 않아도 된다. 버린 안: 구현 세션이 지우고 검증 세션이 대조(ADR-030 T7 꼴, 테스트 무변경 판정에 예외가 다시 필요하다). 주체: 트랙 제안 · 지휘 수용(2026-12-18). ADR-070에 T7과 다른 점을 적었다
- trim-mutate-targeted(트랙) — 지운 테스트 가운데 큰 피해 동작((가) ~ (마))을 보던 것만, 그 테스트가 잡는 꼴로 대상 코드를 임시 복사본에서 한 곳씩 망가뜨려 남는 테스트가 실패하는지 본다. 못 잡으면 그 테스트를 지우지 않는다. 이유: 남는 대표가 같은 동작을 잡는다는 판단은 코드 읽기뿐이고, 지난 거르기(ADR-030)에서 같은 판단이 한 번 틀렸다(「코드를 망가뜨려 본 결과」 100번). 버린 안: 망가뜨리지 않기(그 틀림을 못 찾는다) · 지운 71개 전부(시간이 이 트랙 목적과 어긋난다). 주체: 트랙 제안 · 지휘 수용(2026-12-18)
- trim-again(사용자 결정, 지시문) — 「필요한 테스트」 기준으로 지금 테스트를 다시 거른다. 보안 훅 테스트는 감사에서 뺀다. 주체: 사용자(2026-12-18)
- security-bypass-kept(사용자 결정, 지시문) — 기준에 한 줄: 보안 훅에서는 리뷰가 찾은 우회 입력을 「비슷한 변형」으로 보지 않고 남긴다. 이유: 리뷰가 찾은 우회는 서로 다른 구멍이라, 지우면 같은 구멍이 다시 열려도 테스트가 못 잡는다. 주체: 사용자(AI 추천 수용, 2026-12-18)

### 5. 트레이드오프

- 얻는 것: 표 줄 하나를 고친 단계가 전체(174.7초) 대신 그 줄의 묶음만 돈다. 같은 커밋 두 번째 판정은 몇 초 안에 끝난다
- 잃는 것: 표에서 줄을 지운 커밋이 그 줄의 파일을 바꾸지 않았으면, 다음 커밋에서 그 파일이 바뀔 때 남은 줄의 묶음만 돈다(옛 고르기도 같다). 같은 diff에서 그 파일도 바뀌고 그 묶음이 지금 표에 남지 않으면 전부가 돈다(deleted-row-guard). 같은 커밋 기록은 커밋 밖 환경(설치한 도구 · 사용자 설정 · `.env` 같은 gitignore된 파일)이 바뀐 것을 모른다

### 우리 칸

- 제약: 소유 경로 밖은 고치지 않는다(질문 4가 고르는 코드 경로를 묻는다). 공개 레포다. 플러그인 스크립트는 개발 쪽 파일을 불러오지 않는다(레포 `CLAUDE.md` 「구조」). 보안 훅 테스트는 지우지 않는다(지시문 멈출 조건)
- 가정: 「보안 훅 테스트」는 위험 명령 막기(`block-dangerous-bash.sh` · `deny-patterns.yaml` · 운영 DB · gh 쓰기 계정 · 재귀 강제 삭제) · 비밀값과 식별자 새는 것 막기(identifier-check · secret-scan) · 워크트리 밖 쓰기 막기(worktree-guard)의 테스트다. 확인 방법: 지휘가 1판 보고에서 범위를 본다. 넓게 잡아 덜 지우는 쪽이다
- 가정: 단계 판정은 구현 세션이 커밋한 뒤 깨끗한 트리에서 돈다. 확인 방법: `② IMPLEMENT` 4 · 5의 차례(구현 커밋 → 판정)
- 비기능 수치: 같은 커밋 두 번째 판정은 테스트 명령을 부르지 않는다(시간은 git 명령 몇 번, 미측정: 구현 뒤 1회 / step 2 판정 때). 표 줄 하나를 고친 단계 판정 after는 미측정: step 끝 측정 step / 머지 전
- 사람이 볼 것: 지운 테스트 목록(기준 항목별 이유) · ADR-030에 더한 줄(지시문)

## 자세히

### 6. 목표와 비목표

#### 목표

- 표의 있던 줄을 고친 커밋에서 단계 판정이 고친 줄의 묶음만 고른다(끝 기준 1)
- 같은 커밋 · 같은 명령 · 깨끗한 트리에서 두 번째 판정이 테스트 명령을 다시 부르지 않는다(끝 기준 2)
- 지금 테스트를 「필요한 테스트」 기준으로 다시 걸러 지운 수 · 남긴 수 · 기준 항목별 이유 표를 이 설계서에 싣는다(끝 기준 3)
- ADR-030 「기준을 쓰는 방법」에 사용자가 정한 한 줄을 더한다
- before · after(단계 판정 1회 · 전체 1회)를 나란히 보고한다(끝 기준 4)

#### 비목표

- 테스트 파일 단위로 통과를 기억하기(`hooks/test.sh`가 같은 커밋에서 통과한 파일을 건너뜀): 질문 3 B. 고르지 않으면 비목표다. 다시 볼 조건: 판정이 아닌 길(에이전트가 직접 부른 `test.sh`, PR 전 로컬 검증)의 같은 커밋 다시 돌림이 트랙마다 3번 이상(미측정: 지휘의 트랙 기록 / 다음 트랙 뒤)
- 로컬 검증 스크립트(`local_verify.py`)가 같은 기록을 읽기: 그 스크립트는 머지 조건이 읽는 체크를 올린다. 로컬 파일 기록만 믿고 체크를 올리면, 기록이 틀렸을 때 실패가 머지 조건을 통과한다
- 전체 `test`가 통과한 커밋에서 부분 `$step.test`를 건너뛰기(포함 관계로 건너뜀): 드물다. 정확히 같은 명령만 본다
- 표를 지운 줄의 옛 묶음 고르기: 질문 1 B · 질문 6 B. 고르지 않으면 비목표다
- 테스트를 합쳐 개수 줄이기: 기준이 막는다(「개수를 줄이려고 여러 확인을 하나로 합치지 않는다」)
- 보안 훅 테스트 거르기 · 지난 트랙 「후속」 목록 12개 손대기: 지시문 멈출 조건 · 넘긴 사실

### 7. 대안 비교

질문 1(고친 줄에서 무엇을 고르나)의 비교다. 시간은 지난 트랙 꼴(식별자 검사 줄 묶음에 파일 하나 더함) 기준이다.

| 기준 | A 바뀐 줄의 묶음 전부(추천) | B A + 지운 줄의 옛 묶음 | C 바뀐 묶음 이름만(차이) |
|---|---|---|---|
| 지난 트랙 꼴에서 도는 것 | 그 줄 묶음 둘(identifier-check · worktree-guard) | A와 같다(지운 줄 없음) | 더한 파일 하나(worktree-guard) |
| 지시문 말 「고친 그 줄의 테스트」와 | 맞다 | 맞다(더 넓다) | 좁다 |
| 고르는 코드 | 지금 더한 줄 검사를 바뀐 줄로 넓힘 | A + 지운 줄 펼치기(지운 줄이 지운 파일을 가리키면 오타로 걸려 전부) | 옛 줄과 새 줄을 짝지어야 함(옮김 · 여러 줄 고침에서 짝이 갈림) |
| 표 실수를 잡나 | 바뀐 줄 오타는 전부로 | A와 같다 | A와 같다 |

### 8. 상황별 동작

테스트 고르기(`test_pick.py`, 표 파일이 바뀌었을 때):

| 이럴 때 | 이렇게 |
|---|---|
| 줄을 더하기만 했다 | 지금처럼 더한 줄의 묶음을 고른다 |
| 있던 줄 하나를 고쳤다 | 고친 줄(새 글자)의 묶음만 고른다. 다른 바뀐 파일은 지금처럼 고른다. 고치기 전 줄의 경로가 같은 diff에서 바뀐 파일에 맞고 그 묶음이 고친 줄에 다 남지 않으면 전부(질문 6). 테스트를 더하기만 했으면 고친 줄만 |
| 줄 순서를 바꿨다 | 자리가 바뀐 줄을 바뀐 줄로 보고 그 묶음을 고른다 |
| 줄을 지웠다 | 지운 줄은 고르지 않는다(질문 1). 지운 줄의 경로가 같은 diff에서 바뀐 파일에 맞고 그 묶음이 같은 경로 줄에 다 남지 않으면 전부(질문 6). 고른 묶음이 하나도 없으면 전부 |
| 주석 · 빈 줄만 바꿨다 | 고른 묶음이 없으면 전부(지금과 같다). 다른 파일이 같이 바뀌었으면 그 묶음만 |
| `@` 줄을 고쳤다 | 그 묶음 전부(질문 2). 같은 `@` 이름이 표에 둘이거나 묶음 안에 `{self}` · `{mentions}`가 있으면 전부. 옛 묶음에서 테스트를 뺐으면 전부(질문 6의 적용) |
| 바뀐 줄에 탭 · 묶음이 없거나, 아무 파일에도 안 맞거나, 묶음 이름이 틀렸거나, 묶음이 비었다 | 전부(지금 더한 줄 검사와 같다) |
| 바뀐 줄의 묶음에 `all`이 있다 | 전부 |
| 옛 표를 읽을 수 없거나 줄 끝에 `\r`이 있다 | 전부 |
| `test_pick.py` · `test.sh` · `plugin.json`이 같이 바뀌었다 | 전부(표의 그 줄 그대로) |

판정 스크립트(`tests_pass.py`):

| 이럴 때 | 이렇게 |
|---|---|
| 앞 판정이 같은 머리 커밋 · 같은 명령 목록에서 모두 통과했고, 트리가 깨끗하다 | 명령을 부르지 않고 「이미 통과: 커밋 <짧은 sha> · <기록 시각>」 한 줄 + 종료 0 |
| 트리에 안 올린 변경 · 새 파일이 있다 | 늘 돌린다. 기록을 읽지도 남기지도 않는다 |
| 앞 판정이 실패했다 | 다시 돌린다(실패는 기록하지 않는다) |
| 브랜치 시작점이 바뀌었다(기준 브랜치가 앞으로 감) | 명령 글자가 달라 다시 돌린다 |
| 기록 파일이 없거나 깨졌다 | 기록 없음으로 보고 돌린다 |
| 기록 파일을 쓸 수 없다 | 판정 결과는 그대로 내고 경고 한 줄 |
| 다른 worktree | 기록이 worktree마다 따로라 서로 건너뛰게 하지 않는다 |
| 앱별 verify에서 한 앱만 실패 | 다시 돌릴 때 모든 앱을 돌린다(기록은 전부 통과일 때만) |

### 테스트 계획

| AC | Given | When | Then |
|---|---|---|---|
| AC-1 | 임시 레포의 표에서 있던 줄 하나의 묶음을 바꿔 커밋했다 | 테스트 고르기를 부른다 | `pick`이고, 고친 줄의 묶음만 나온다(끝 기준 1) |
| AC-2 | 있던 줄을 고쳤는데 고친 줄의 경로가 아무 파일에도 안 맞는다 | 테스트 고르기를 부른다 | `all` |
| AC-3 | `@` 줄에 테스트 파일 하나를 더했다 | 테스트 고르기를 부른다 | 그 묶음 전부가 나온다. 같은 이름 `@` 줄을 하나 더 두면 `all` |
| AC-4 | 판정이 한 번 통과한 커밋, 트리 깨끗 | 판정 스크립트를 다시 부른다 | 테스트 명령이 불리지 않고(부름 횟수 파일 그대로) 「이미 통과」 한 줄 · 종료 0(끝 기준 2) |
| AC-5 | AC-4에서 트리에 파일 하나를 고쳐 둔다 | 다시 부른다 | 테스트 명령이 불린다 |
| AC-6 | 첫 판정이 실패했다 | 같은 커밋에서 다시 부른다 | 테스트 명령이 불리고 종료 1 |
| AC-7 | 거르기 목록이 승인됐다 | 지운다 | 지운 테스트 · 남긴 수 · 기준 항목별 이유 표가 설계서에 있다 👤 지운 테스트 목록 |
| AC-8 | — | ADR-030을 고친다 | 「기준을 쓰는 방법」에 지시문의 줄이 있고 결정 주체 · 날짜가 붙는다 👤 ADR-030 갱신 줄 |
| AC-9 | 고친 뒤 | 단계 판정 1회 · 전체 1회를 잰다 | before와 나란히 보고한다(끝 기준 4) |
| AC-10 | 넓은 줄(`*.txt → main`)과 좁은 줄(`a.txt → tests/a.sh`)이 있는 표에서 좁은 줄을 지우거나 그 묶음을 `tests/b.sh`로 바꾸고, `a.txt`도 같이 바꿨다 | 테스트 고르기를 부른다 | `all`(넓은 줄의 묶음만 고르지 않는다). 묶음에 `tests/b.sh`를 더하기만 했으면 `main` · `tests/a.sh` · `tests/b.sh` |
| AC-11 | `@g → tests/c.sh tests/b.sh`를 커밋한 표 | `@g`에서 `tests/b.sh`를 빼고 `@g`를 쓰는 `c.txt`를 고친 뒤 테스트 고르기를 부른다 | `all` |

### 9. 열린 질문과 누가 정하나

| # | 정할 것 | 선택지(고르면 생기는 일) | 추천 + 이유 체인 | 근거 파일:줄 | 개인 기록 관련 사실 | 주체 · 이유 |
|---|---|---|---|---|---|---|
| 1 | 표의 있던 줄을 고쳤을 때 무엇을 고르나 | A 새 표에서 바뀐 줄(더함 · 고침 · 옮김)의 묶음 전부. 지운 줄은 안 고른다(지난 트랙 꼴: 묶음 둘) / B A + 지운 줄의 옛 묶음(지운 줄이 지운 테스트를 가리키면 오타로 걸려 전부가 돈다) / C 옛 줄과 새 줄의 묶음 차이만(가장 적게 돌지만 옛 줄 · 새 줄 짝짓기가 옮김 · 여러 줄 고침에서 갈린다) | A: 지금 「더한 줄」 검사를 「바뀐 줄」로 넓히기만 한다 → 검사 규칙이 하나라 오타는 지금처럼 전부로 떨어진다 → 지운 줄은 테스트 결과를 바꾸지 못해 돌려도 얻는 것이 없다 → 궁극: 지시문 말 「고친 그 줄의 테스트만」과 맞고, 단계 판정이 전체 대신 그 줄만 돈다 | `hooks/test_pick.py:51-72` · `:147-167` | 없음 | 사용자(2026-12-18, 지휘 경유, AI 추천 수용) |
| 2 | `@` 묶음 줄을 고쳤을 때 | A 그 묶음 전부를 고른다. 같은 이름이 둘이거나 `{self}` · `{mentions}`가 들면 전부 / B 지금처럼 전부 | A: 표 머리 설명이 새 테스트 파일을 `@docs` · `@hooks`에 넣으라고 한다 → 새 테스트를 더하는 흔한 단계가 `@` 줄을 고친다 → B면 그 단계마다 전부가 돈다 → 궁극: 지난 트랙의 13번 전부 돌기가 `@` 줄 고침으로 다시 생긴다 | `hooks/test-map.tsv:17-18` · `:21-23` · `hooks/test_pick.py:151` | 없음 | 사용자(2026-12-18, 지휘 경유, AI 추천 수용) |
| 3 | 같은 커밋에서 이미 통과한 것을 어디서 기억하나 | A 판정 스크립트가 판정 단위로(머리 커밋 + 명령 목록 + 깨끗한 트리, git 폴더 안 기록 파일). 플러그인이라 다른 하네스 레포의 판정도 덕을 본다. 소유 경로 안 / B 테스트 명령(`hooks/test.sh`)이 테스트 파일 단위로. 판정 · 직접 부른 `test.sh` · PR 전 로컬 검증 모두 덕을 보고, 일부만 실패한 뒤 다시 돌 때 실패한 파일만 돈다. 이 레포만 · 소유 경로 밖 / C 둘 다 | A: 끝 기준이 「같은 커밋 두 번째 판정」이다 → 판정 스크립트 하나만 고치면 닿는다 → 기록은 모든 명령이 통과했을 때만 남아 실패를 통과로 바꿀 길이 좁다 → 궁극: 판정이 다시 돌지 않으면서 「실패를 통과로 판정」(기준 (마)) 위험을 늘리지 않는다 | `tests_pass.py:71-80` | 없음 | 사용자(2026-12-18, 지휘 경유, AI 추천 수용) |
| 4 | 소유 경로에 고르는 코드를 더하나(범위) | A `hooks/test_pick.py`를 더한다(1 · 2의 코드가 여기 있다) / B 더하지 않는다(할 일 1을 할 수 없다) | A: 할 일 1의 동작은 이 파일 안에 있다 → 표 · 판정 스크립트만으로는 고를 수 없다 → 궁극: 끝 기준 1을 채운다. 질문 3이 B · C면 `hooks/test.sh`도 더한다 | `hooks/test.sh:61-71` · `hooks/test_pick.py:93-96` | 없음 | 지휘(2026-12-18, A). 질문 3이 B · C면 `hooks/test.sh`도 더한다 |
| 5 | 결정 기록 번호와 ADR-030 갱신 줄 수(범위) | A 1 · 2 · 3을 새 ADR(번호 발급)에 적고, ADR-030에는 할 일 4의 줄 + 머리 「갱신:」 줄(새 ADR이 「표에 줄만 더했을 때」를 바꾼다) 두 줄 / B 새 ADR만, ADR-030은 할 일 4의 한 줄만(ADR-030을 읽는 사람이 고르기 규칙이 바뀐 것을 모른다) | A: ADR-030 머리에 이미 「갱신: ADR-034」 꼴이 있다 → 같은 꼴로 한 줄 더하면 옛 규칙을 읽는 사람이 새 ADR로 간다 → 궁극: 고르기 규칙의 정본이 둘로 갈려 다음 트랙이 옛 규칙대로 표를 고치는 일을 막는다 | `docs/test-trim-2026-11-30/ADR.md:7` | 없음 | 지휘(2026-12-18, A). 새 ADR 번호 ADR-070(지휘 발급) |
| 6 | 지운 줄 · 고치기 전 줄의 경로가 같은 diff에서 바뀐 파일에 맞을 때 무엇을 고르나(새 맥락 리뷰 뒤) | A' 지금 표의 같은 경로 줄이 옛 묶음을 다 품지 않을 때만 전부(더하기 · 옮기기만이면 그 줄만) / A 늘 전부(테스트를 더하며 그 줄의 파일도 고친 트랙이 단계마다 전부를 돈다) / B 옛 줄의 묶음을 같이 고른다(덜 돌지만 옛 표의 `@` 정의까지 펼쳐야 해 코드가 는다) / C 지금대로(보안 훅 테스트가 그 PR에서 빠질 수 있다) | A': 빠지는 테스트가 있을 때만 전부를 돈다 → 리뷰가 찾은 구멍(줄 지움 · 묶음에서 테스트를 뺌)은 막힌다 → 테스트를 더하는 흔한 단계는 그 줄만 돈다 → 궁극: 「놓치는 쪽으로 실패하지 않는다」(ADR-025 · ADR-030)를 지키면서 이 트랙 목적이 일부 트랙에서 사라지지 않는다 | `hooks/test_pick.py:66-67` | 없음 | 사용자(2026-12-18, 지휘 경유, AI 추천 수용. 처음 A를 골랐다가 같은 날 A'로 좁힘) |

### 테스트 거르기 결과

검증 세션이 감사 에이전트 넷에 묶음을 나눠 맡기고(테스트 코드와 대상 코드를 읽고 판정, 실행하지 않음), 지움 · 애매 행을 다시 봤다. 기준 원문은 ADR-030 「필요한 테스트」다.

| 묶음 | 테스트 수 | 남김 | 지움 |
|---|---|---|---|
| 보안 훅 구역(감사 밖) | 195 | 195 | 0 |
| 학습용 · 튜토리얼 검사 | 135 | 107 | 28 |
| 카드 · 릴리스 · 문서 검사 · 세션 열기 | 132 | 112 | 20 |
| 장부 · 불편 원장 · 본문 보안 밖 구역 · 테스트 장치 | 119 | 111 | 8 |
| unittest 다섯 파일 안(출력은 파일당 1줄) | 77 | 75 | 2 |
| 합 | 658 | 600 | 58 |

- 기준별 지움: 2(비슷한 변형) 30 · 3(드문 입력 · 정상 작동 하나만) 28. 감사가 지움으로 본 71개 중 12개는 아래 「망가뜨려 보고 남긴 것」으로 되살렸다
- 새 맥락 리뷰 뒤 하나를 더 되살렸다: `겹침: 트랙 표가 없을 때 앞부분만 같은 다른 브랜치끼리는 셈`(본문 [2-g]). 같은 실행에서 남은 단언이 「없음」 하나뿐이라, 그 레포에서 스크립트가 오류로 끝나도 통과했다. 같은 리뷰가 `src 허용 밖 값`의 기준 칸을 2에서 3으로 바로잡았다(area 검사와 다른 if다)
- 테스트 출력 줄 수: 590 → 534. 지우기 직전 590은 before 586에 이 트랙 step 1의 test-pick 4개를 더한 수다. 셸 테스트 56개를 지웠고, unittest 안 지움 2개는 출력 줄 수를 바꾸지 않는다
- 큰 피해 동작((가) ~ (마))은 지운 뒤에도 동작마다 대표가 남는다. 남는 대표의 이름은 아래 목록의 마지막 칸이고, 이름이 테스트 출력에 그대로 있는지 스크립트로 맞춰 봤다(59개 모두 있음, 되살리기 전)
- 학습용 검사 스크립트는 조건 줄(다른 if · 다른 문구)마다 동작 하나로 봤다(`deny-patterns.yaml`의 「id 하나 = 동작 하나」와 같은 읽기). 검사 스크립트 하나를 기능 하나로 읽으면 최대 46개가 더 지움 후보다(계산, 이번에 지우지 않음)

**애매해서 남긴 것(4개, 「확실하지 않으면 남긴다」)**

| 테스트 | 감사 판정 | 남긴 이유 |
|---|---|---|
| `render_slot_in_long_double_quote_exit2`(세션 열기) | 애매 | 리뷰가 값 속 `$( )`가 실제로 실행되는 것을 재현한 우회 입력이다. 훅은 아니지만 명령을 만들어 실행하는 스크립트라 「보안 우회 입력은 남긴다」와 같은 위험이다 |
| `learn_second_brain_root_symlink_blocked`(학습용 저장 경로) | 지움 | 세컨드브레인 경로 자체가 링크인 경우다. 남는 링크 테스트는 저장 후보 쪽 링크만 본다. 뿌리 쪽 링크 풀기를 빼는 변경은 이것만 잡을 수 있다((라)) |
| `plugin_lv_pr_ci_skips`(로컬 검증) | 지움 | PR CI가 있는 레포에서 CI 체크가 붙기 전에 local-test만 올라가면 머지 가드가 CI 없이 통과시킬 수 있다(확인 안 함, (마)) |
| `test_no_harness_json_exits_2`(판정 스크립트) | 지움 | 설정 파일 읽기 실패 갈래를 지나는 유일한 테스트다. 그 갈래가 종료 0으로 바뀌면 남는 테스트로는 못 잡는다((마)) |

**망가뜨려 보고 남긴 것(12개, trim-mutate-targeted)**

지운 71개의 「지키는 동작」을 읽고, 큰 피해 동작((가) ~ (마))을 보던 16개를 검증 세션이 골랐다(고른 판단은 추정). 건마다 임시 복사본에서 대상 코드를 한 곳 망가뜨리고, 원래 테스트와 남는 테스트를 따로 돌렸다. 16건 모두 원래 테스트는 고장을 잡았다(dry-run 1건은 단언을 읽어 추정, 나머지는 실행해 확인). 남는 테스트가 못 잡은 12건은 지우지 않았다.

| 지운 테스트 | 피해 | 만든 고장 | 남는 테스트 | 결과 |
|---|---|---|---|---|
| `learn_wrong_second_brain_blocked` | (라) | 틀린 문항 모드만 세컨드브레인 막기를 건너뜀 | 못 잡음(남는 wrong 호출 셋은 저장 폴더가 세컨드브레인 밖) | 남김 |
| `learn_wrong_suffix_no_clash` | (나) | 번호를 HTML 이름 쪽에 붙임 | 잡음(`learn_wrong_no_overwrite` · `learn_dangling_link_not_free`) | 지움 |
| `learn_solved_no_overwrite` | (나) | 풀이 기록 모드만 빈 이름 찾기를 건너뜀 | 못 잡음(풀이 기록 모드를 부르는 테스트가 남지 않음) | 남김 |
| `render_missing_config_exit1` | (가) | 설정 파일 없음의 종료 1을 2로 | 못 잡음 | 남김 |
| `render_empty_command_exit1` | (가) | 공백뿐인 틀 검사를 「없음」 검사로 | 못 잡음 | 남김 |
| `render_broken_json_exit1` | (가) | 깨진 JSON의 종료 1을 2로 | 못 잡음 | 남김 |
| `render_unknown_slot_exit2` | (가) | 모르는 자리 검사를 끔 | 못 잡음 | 남김 |
| `render_required_slot_missing_exit2` | (가) | 꼭 있을 자리 검사를 끔(종료 0과 effort 없는 명령 한 줄이 나옴) | 못 잡음 | 남김 |
| 넘김 도구 없음: 마지막 글에서 결과 줄 | (마) | 마지막 글을 읽지 않음 | 못 잡음 | 남김 |
| 확인 필요 하나: failure | (마) | ⚠를 ⚠️로 바꿔 적기를 지움 | 못 잡음 | 남김 |
| 굵은 등급 · VS16 없는 ⚠ 도 센다 | (마) | 등급을 줄 머리에서만 찾음 | 못 잡음 | 남김 |
| 번호가 다시 나와도 처음 등급을 쓴다 | (마) | 같은 번호의 뒤 등급으로 덮음 | 못 잡음 | 남김 |
| `plugin_lv_untracked_hidden_no_run` | (마) | 돌리기 전 검사에서 숨긴 새 파일 보기를 뺌 | 못 잡음(뒤쪽 검사가 상태를 막지만 명령은 돈다) | 남김 |
| `local_verify_dirty_tree_no_run` | (마) | 돌리기 전 변경 검사를 건너뜀 | 잡음(`plugin_lv_dirty_tree_no_run`) | 지움 |
| append --dry-run: 원장 · 월별 무변경 · stdout 에 행과 항목 | (나) | dry-run 뒤 돌아가지 않고 원장에 씀 | 잡음(weekly --dry-run, 원장 무변경 단언) | 지움 |
| `test_broken_conductor_json_stops_with_position` | (나) | 깨진 JSON을 빈 설정으로 봄 | 잡음(`test_wrong_shapes_stop`의 깨진 settings.json) | 지움 |

- 감사는 「같은 코드 줄을 지난다」로 묶었지만, 되살린 12개는 그 줄 안의 갈래(모드 · 종료 코드 · 등급 정규화)가 따로 있었다. 코드 읽기만으로 「비슷한 변형」을 고르면 이 갈래를 놓친다

**지운 테스트 목록(58개)**

| # | 구역 | 지운 테스트 | 기준 | 이유 | 같은 동작을 지키는 남는 테스트 |
|---|---|---|---|---|---|
| 1 | explain-learn-check | `reflect_ask_four_fails` | 3 | 같은 조건 줄(2~3개). 틀 자리가 3개라 4개는 드묾 | `reflect_ask_one_fails` |
| 2 | explain-learn-check | `reflect_ask_empty_item_fails` | 2 | 틀의 `<li><!-- 채움: 질문 --></li>` 세 칸이 같은 거름(L462)으로 질문 0개 줄을 내고 template_only_trace가 그 줄을 단언 | `learn_check_template_only_trace` |
| 3 | explain-learn-check | `learn_check_like_old_header_fails` | 2 | 「~같다」를 따로 보는 코드 없음. 같은 조건 줄(「한 장면」 머리 없음) | `learn_check_like_arrive_missing_fails` |
| 4 | explain-learn-check | `learn_check_like_old_map_fails` | 2 | 같은 조건 줄(「장면:」으로 시작 안 함), span을 지우나 글을 바꾸나의 차이 | `learn_check_like_map_missing_fails` |
| 5 | explain-learn-check | `learn_check_trace_slot_principle_callback_fails` | 2 | 층 자리 조건(L377-379)은 slot_concept와 같고, 콜백 빼기(L374)는 callback_skipped_ok가 지킴 | `learn_check_trace_slot_concept_fails` · `learn_check_trace_callback_skipped_ok` |
| 6 | explain-learn-check | `learn_check_trace_zone_name_empty_fails` | 2 | `not name` 쪽은 틀의 data-zone="" 상자가 같은 줄을 내고 template_only_trace가 세 그림의 trace 줄을 단언 | `learn_check_template_only_trace` |
| 7 | explain-learn-check | `learn_check_analogy_ok` | 2 | callback_same_skeleton_ok가 같은 기본 비유 analogy('fig-concept-analogy')를 넣고 종료 0을 단언 | `learn_check_analogy_callback_same_skeleton_ok` |
| 8 | explain-learn-check | `learn_check_analogy_why_bad_fails` | 2 | 같은 조건 줄 · 같은 문구(없음 · 틀림) | `learn_check_analogy_why_missing_fails` |
| 9 | explain-learn-check | `learn_check_analogy_for_dangling_fails` | 2 | 같은 조건 줄(`target is None or kind != trace`) · 같은 문구 | `learn_check_analogy_for_not_trace_fails` |
| 10 | explain-learn-check | `learn_check_title_filled_passes` | 2 | 주간 견본이 채운 <title>로 같은 title_lines를 지나 종료 0을 단언 | `learn_check_weekly_fixture_ok` |
| 11 | explain-learn-path | `learn_wrong_suffix_no_clash` | 2 | 같은 줄(L236 · _first_free). 이름 꼴 X.wrong-2.md는 wrong_no_overwrite가 단언하고, 스크립트는 경로만 내 있던 파일을 쓰지 않음 | `learn_wrong_no_overwrite` |
| 12 | explain-learn-path | `learn_review_skips_plain_wrong_with_linked_html` | 2 | 같은 줄(L189), WRONG_RE가 두 꼴을 함께 받음. elq2 ⑤는 테스트가 덮는 꼴을 넓힌 것(리뷰) | `learn_review_skips_wrong_with_linked_html` |
| 13 | explain-learn-path | `learn_path_review_fe_ignores_bokseup` | 2 | area_same_only와 같은 줄, 다른 갈래 값만 「복습」으로 바꾼 입력 | `learn_review_area_same_only` |
| 14 | explain-learn-path | `learn_path_review_no_area_unchanged` | 3 | 스킬은 늘 `review <갈래>`로 부름(SKILL.md:105). 이름 순 마지막 고르기는 남는 대표가 지킴 | `learn_review_picks_3day_and_wrong` |
| 15 | explain-learn-path | `learn_review_past_falls_to_7day_when_3day_unsolved` | 3 | 3일 전 후보가 모두 안 푼 경우 · 번호 붙은 풀이 기록. 지우면 7일 넘어감은 남는 테스트가 못 봄 | `learn_review_past_needs_solved` |
| 16 | explain-learn-path | `learn_list_includes_solved` | 2 | 같은 LEARN_RE의 다른 파일 꼴. 빠져도 파일은 저장 폴더에 남아 잃지 않음 | `learn_list_only_learning_files` |
| 17 | explain-weekly | `learn_check_weekly_quiz_three_fails` | 2 | 같은 조건 줄(`!= 2`), 위쪽만 바꾼 입력 | `learn_check_weekly_quiz_count_fails` |
| 18 | explain-weekly | `learn_check_weekly_nfd_area_pass` | 2 | 294와 같은 정규화 걱정을 갈래 칸으로 옮긴 입력(wrv 재리뷰 재현). 294를 지우면 이것도 지움(기준 3) | `learn_check_weekly_nfd_topics_pass` |
| 19 | explain-weekly | `learn_check_weekly_topics_bad_exit2 — 종료 2와 stderr 한 줄 「learn_check: broken.json: JSON 아님」` | 2 | 같은 동작(목록 파일 오류 → 종료 2 한 줄), 오류 종류만 다름 | `learn_check_weekly_topics_bad_exit2` |
| 20 | explain-weekly | `learn_check_weekly_topics_bad_exit2 — 종료 2와 stderr 한 줄 「learn_check: badarea.json: 모르는 갈래 ` | 3 | 목록 값 검증 오류 | `learn_check_weekly_topics_bad_exit2` |
| 21 | explain-weekly | `learn_check_weekly_args_exit2 — 종료 2와 stderr 한 줄 「learn_check: learn.html: 학습용 꼴에는 --topic` | 2 | 같은 규칙(ADR-058 결정 2)의 반대 방향 | `learn_check_weekly_args_exit2` |
| 22 | explain-learn-shot | `learn_shot_no_figures_line` | 3 | 스킬은 검사 종료 0일 때만 렌더하고 검사가 실물 그림 셋을 요구해 흐름에서 거의 안 옴 | `learn_shot_renders_trace_and_analogy` |
| 23 | tutorial-page-api | `page_api_api_def_inner_calls_followed` | 3 | 리뷰 [c54f8d7-3]에서 만든 입력(한 훅이 글자 주소 fetch와 다른 API를 함께 부름) | `page_api_wrapper_layers_use_literal_url` |
| 24 | tutorial-page-api | `page_api_large_page_not_quadratic` | 3 | 리뷰 [c54f8d7-2], 큰 피해 아님. 지우면 속도는 남는 테스트가 못 봄 | `page_api_alias_barrel_namespace_common_layout` |
| 25 | tutorial-page-api | `page_api_absolute_import_hidden` | 3 | 리뷰 🟢, 절대 경로 import는 드묾. 레포 밖을 읽지 않는 것은 inside()(L485)가 막고 남는 대표가 지킴 | `page_api_outside_root_not_read` |
| 26 | tutorial-page-api | `page_api_keyword_quote_is_string` | 3 | 리뷰 2회차, 키워드 뒤 붙여 쓴 따옴표는 포매터를 거친 코드에 드묾. 문자열 속 이름 안 따라가기는 남는 대표가 지킴 | `page_api_string_comment_names_ignored` |
| 27 | tutorial-page-api | `page_api_english_word_quote_not_string` | 2 | jsx_apostrophe와 같은 함수(quote_opens), 따옴표 앞 낱말만 바꾼 입력(리뷰 3회차) | `page_api_jsx_apostrophe_not_string` |
| 28 | conductor-learn-line | `learn_line_script_missing` | 2 | 없음 · 실패 모두 run()의 returncode≠0 → None 한 갈래. 실패 쪽(출력까지 있음)이 더 강하게 봄 | `learn_line_script_fails` |
| 29 | catalog-card | `cc-repo-ssh-form` | 2 | cc-repo-no-owner 와 같은 정규식 갈래(REQUIRED_KEYS repo)에서 걸린다. 리뷰 입력 | `cc-repo-no-owner` |
| 30 | catalog-card | `cc-missing-source-kind` | 2 | cc-missing-key-model 과 같은 REQUIRED_KEYS 루프 「키 없음」 갈래 | `cc-missing-key-model` |
| 31 | catalog-card | `cc-no-card-exit2` | 3 | 해 없음(보내지 않을 뿐) | `cc-to-needs-card` |
| 32 | catalog-card | `cc-block-field-twice` | 3 | (리뷰 fc07928-1). 주석은 「실패를 통과로」라 하지만 (마)는 머지 · sdd · 릴리스 판정이고 카드 검사는 밖 | `cc-valid-card-json` |
| 33 | catalog-card | `cc-first-block-no-name` | 3 | (리뷰 e3868fb-1) | `cc-valid-card-json` |
| 34 | catalog-card | `cc-summary-field-word-pass` | 3 | 통과 쪽 드문 입력(리뷰 86c35d7-1). 깨지면 거절 쪽(통과로 새지 않음) | `cc-valid-card-json` |
| 35 | catalog-card | `cc-empty-name-tech` | 3 | (리뷰 fc07928-1) | `cc-valid-card-json` |
| 36 | catalog-card | `cc-unknown-source-kind-new` | 3 | 목록 밖 값을 new 로 알리는 것은 cc-valid-card-json 의 category new 와 같은 알림 | `cc-valid-card-json` |
| 37 | catalog-card | `cc-form-missing` | 3 |  | `cc-form-in-json` |
| 38 | catalog-card | `cc-form-unknown-value` | 3 |  | `cc-form-in-json` |
| 39 | catalog-card | `cc-to-no-setting` | 3 | 해 없음(보내지 않을 뿐) | `cc-to-reads-setting` |
| 40 | catalog-card | `cc-names-empty-exit1` | 3 |  | `cc-names-outside-store` |
| 41 | catalog-card | `cc-names-no-setting` | 3 |  | `cc-names-outside-store` |
| 42 | stack-packs | `sp-old-folders-gone 옛 프론트 · 백엔드 팩 폴더 · 공통 react-components.md 가 없다` | 3 | 이전 끝 상태 확인. 옛 폴더가 남아도 판정표에 없어 깔리지 않는다(앞 거르기가 fill-ci 「harness-init 본문에 플레이스홀더 표 없음」을 같은 꼴로 지움) | `sp-judge-table-packs 판정표 팩마다 pack.md · rules/, 프론트 fe/nextj…` |
| 43 | stack-packs | `sp-be-paths-frontmatter be/rules 공통 규칙과 be 스택 층 규칙이 1개 이상이고 공통 규칙에 pa…` | 2 | paths: 는 sp-paths-frontmatter 가 모든 팩 규칙(**/rules/*.md)으로 이미 본다. be 공통 rules · 스택 층 있음은 sp-name-unique(빠진 층) · sp-judge-t… | `sp-paths-frontmatter fe/ 아래 규칙이 1개 이상이고 모든 팩 규칙에 paths: 가 있다` |
| 44 | review-status | `resolved 에 적은 앞 번호를 본문에 다시 써도 지운다` | 2 | 앞 🟡 고침의 통과 쪽 변형(리뷰 2회차). 에이전트 글은 본문에서 앞 번호를 대괄호 없이 쓰라 한다. 깨지면 failure 쪽 | `앞 🟡 고침: success · 장부 비움` |
| 45 | local-verify | `local_verify_dirty_tree_no_run` | 2 | 껍데기는 exec 만 하고 같은 검사(local_verify.py)를 plugin_lv_dirty_tree_no_run 이 본다 | `plugin_lv_dirty_tree_no_run` |
| 46 | plugin-entry | `entry_root_via_symlink` | 3 | 드문 부름(설계서 엣지 축 입력). bin/ 은 버전 폴더째 PATH 에 오른다 | `entry_root_from_other_cwd` |
| 47 | plugin-entry | `entry_usage_without_args` | 3 | 사용법 오류(앞 거르기도 fill-ci 「인자 없음 → exit 2 · usage」를 지움) | `entry_root_from_other_cwd` |
| 48 | plugin-entry | `entry_usage_on_unknown_arg` | 3 | 사용법 오류 | `entry_root_from_other_cwd` |
| 49 | 2-g | `--compact 에 겹침 수` | 2 |  | `레포별 트랙 한 줄 + 열린 지휘 이슈` |
| 50 | 2-g | `겹침: phase 브랜치는 트랙 브랜치와 겹침으로 세지 않음` | 2 |  | `겹침: 트랙 표가 없어도 phase 브랜치는 트랙 브랜치와 같은 트랙` |
| 51 | 2-g | `겹침: 다른 트랙끼리는 같은 트랙 worktree가 있어도 셈` | 3 |  | `겹침: 같은 트랙이라도 별개 PR끼리는 셈` |
| 52 | 2-g | `겹침: 끝난 worktree 브랜치로는 묶지 않음` | 3 |  | `겹침: 같은 트랙이라도 별개 PR끼리는 셈` |
| 53 | 3-b | `통과: src/test/kotlin/app/order/PayServiceTest.kt` | 2 |  | `통과: src/other/b.ts` |
| 54 | harness-gaps-append | `append --dry-run: 원장 · 월별 무변경 · stdout 에 행과 항목` | 2 |  | `weekly --dry-run: 원장 · 월별 무변경 · 쓸 행을 stdout(AC10)` |
| 55 | ledger-audit-path | `la-path-sibling-prefix-ok` | 2 |  | `la-path-default-dir` |
| 56 | ledger-intent | `src 허용 밖 값 → exit 2 · 줄 안 늘어남` | 3 | 드문 입력. area 검사와 다른 if라 남는 테스트가 같은 갈래를 지나지 않는다(새 맥락 리뷰, 기준 2 → 3) | `거부: 허용 밖 area` |
| 57 | seat-setup | `BadInput.test_broken_conductor_json_stops_with_position` | 2 | (같은 read_json을 거친다. 덮어쓰지 않기는 남는 대표의 settings.json 「{깨짐」 · conductor.json 칸 종류 케이스가 지키고, 이 테스트만의 몫은 위치 글자) | `BadInput.test_wrong_shapes_stop` |
| 58 | mis-eval | `MisEvalCase.test_project_dir_name_rejects_non_ascii` | 3 | (작업 자리는 mkdtemp ASCII 경로이고, prepare · run이 비ASCII 자리를 따로 거절한다. 틀려도 이어받기 실패로 무효가 되어 드러난다) | `MisEvalCase.test_project_dir_name_replaces_non_alnum` |

## 아주 자세히

### 10. 상세 설계

**테스트 고르기 `hooks/test_pick.py`**

- `added_lines(since, path, table)`를 `changed_lines(…)`로 바꾼다. `difflib.SequenceMatcher(None, old, new, autojunk=False)`의 `replace` · `insert` 구간에서 새 표 쪽 줄을 돌려준다. 옛 표를 못 읽거나 `\r`이 있으면 `None` → 전부
- 바뀐 줄마다(주석 · 빈 줄은 건너뜀):
  - `@` 줄: 지금 표에서 같은 이름의 `@` 줄이 둘 이상이면 전부. 묶음 안에 `{self}` · `{mentions}`가 있으면 전부. 아니면 묶음을 펼친다(오타 · 빈 묶음은 지금처럼 전부)
  - 다른 줄: 지금 더한 줄 검사 그대로(탭 · 묶음 없음, 아무 파일에도 안 맞음, 모르는 묶음, 빈 묶음 → 전부)
- 표 파일 자신이 낸 `all`을 빼는 자리(`:145`)는 그대로다. 「더하기만 했으면」 조건이 「바뀐 줄을 읽을 수 있으면」으로 바뀐다
- 표 머리 설명(`hooks/test-map.tsv:14-16`)을 새 규칙으로 고친다

**판정 스크립트 `tests_pass.py`**

- 기록 파일: `git rev-parse --git-path claude-harness/tests-pass.json`(worktree마다 따로). 꼴: `{"head": "<sha>", "cmds": [["<폴더>", "<명령>"], …], "at": "<ISO 시각>"}`. 마지막 통과 하나만 둔다
- 판정 앞: `git status --porcelain --untracked-files=all`이 비었고 기록의 `head` · `cmds`가 지금과 같으면 명령을 부르지 않고 `테스트 통과: 이미 통과 — 커밋 <sha7> · <at>에 같은 명령이 통과했다` + 종료 0
- 판정 뒤: 모두 통과했고, 판정 앞뒤 트리가 깨끗하고 머리 커밋이 그대로면 기록을 쓴다. 못 쓰면 stderr에 경고 한 줄, 종료 코드는 판정 그대로
- 명령 글자는 `{since}`를 넣은 뒤의 글자라, 브랜치 시작점이 바뀌면 기록과 맞지 않는다

**테스트 다시 거르기**

- 검증 세션이 승인된 목록대로 지운다. 지운 뒤 목록과 diff를 스크립트로 맞춰 본다(목록의 이름이 출력에서 빠졌고, 목록 밖 이름은 그대로인지). 새 맥락 리뷰가 그 대조를 다시 본다

### 11. 공통 관심사

- 보안: 같은 커밋 기록은 같은 worktree의 다른 프로세스(구현 세션 포함)도 쓸 수 있다. 판정 스크립트는 이것을 막지 않는다(테스트 무변경 판정도 같은 환경에서 돈다). 건너뛸 때 기록 시각을 보여 검증 세션이 자기가 판정한 커밋인지 알 수 있게 한다. 나눔 모드 절차(`plugins/claude-harness/skills/sdd/references/implement.md` 「② IMPLEMENT」 5)가 「처음 판정하는 커밋에서 『이미 통과』가 나오면 기록을 지우고 다시 돈다」를 둔다(새 맥락 리뷰가 절차에 없던 것을 찾음, 주체: 지휘, 2026-12-18). 머지 조건이 읽는 체크(로컬 검증)는 기록을 읽지 않는다
- 개인정보: 기록에는 커밋 sha · 명령 글자 · 시각만 있다. 커밋하지 않는 git 폴더 안 파일이다
- 운영: worktree를 지우면 기록도 같이 지워진다. 다시 돌리고 싶으면 기록 파일을 지운다
- 비용: 판정마다 git 명령 서너 번이 는다(미측정: step 2 판정 때)

### 12. 배포와 롤백

- 개발 쪽(`test_pick.py` · 표 · 테스트 지우기)은 머지하면 바로 쓴다. 되돌리기: 되돌림 커밋
- `tests_pass.py`는 플러그인이라 부 버전을 올린다(0.83.0 → 0.84.0). 사용자는 다음 릴리스 업데이트에서 받는다. 되돌리기: 되돌림 커밋 + 패치 릴리스. 남은 기록 파일은 옛 판정이 읽지 않아 해가 없다
- 버전 파일이 바뀌면 표가 전부를 고른다. PR 직전 전체 1회는 로컬 검증 스크립트가 돈다

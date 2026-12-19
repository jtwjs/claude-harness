# 루트 정리와 phases 생명주기 설계 문서 (rot)

> 트랙 rot. 검증 세션이 썼다(2026-12-19, 최종본). 정할 것 0. 결정은 ADR-074다.

## 가설

- 가설: `phases/`를 한 작업 동안만 두면, 현황 표시가 옛 작업을 지금 작업으로 잘못 보이는 일이 없어진다.
- 재는 법: main에서 딴 새 브랜치에서 트랙 현황 · 상태줄 · 하루 마감이 옛 묶음을 보이는 수를 센다. before는 셋 다 옛 묶음을 보인다(아래 「맥락」).
- 틀린 신호: 지운 묶음의 기록이 필요한데 데이터 폴더에도 git 이력에도 없는 일이 1번 이상 나온다.

## 간단히

### 1. 한 줄 요약

- `phases/`를 계획 커밋 때 만들고 마무리 PR 전에 지우는 임시 파일로 바꾸기로 정했다. 지금 main의 63묶음은 숫자를 레포 밖 데이터 폴더로 복사하고 지운다.

### 2. 문제

- 방금 딴 브랜치에서 트랙 현황을 보면, 시작도 안 한 이 트랙이 「⛔ wgd 6/8」로 막힌 것처럼 나온다. 끝나지 않은 채 main에 남은 옛 묶음을 읽기 때문이다.

### 맥락

사용자 결정(지휘가 넘김, 다시 묻지 않는다)

- 계획 커밋 때 만들고, 마무리 PR 전에 숫자를 `~/.claude/harness-data/`로 복사한 뒤 지우는 커밋을 만든다. main에는 `phases/`가 없다.
- 지금 main의 묶음도 옮기고 지운다. 끝나지 않은 outcome-eval · wgd도 지운다.
- `BACKLOG.md` · `.claude/observations.md`는 규칙 백로그 자리와 지표 후보로 가른다. 지표 후보의 자리는 처음에 harness-studio였다. 구현 중에 사용자가 harness-studio에는 아직 파일을 두지 않기로 해 이 레포 `docs/metric-candidates.md`로 바뀌었다(2026-12-19).
- 이 트랙 자신이 나눔 모드 확인 한 번이다.

확인함(2026-12-19, 이 작업 폴더의 파일과 명령 출력)

- `phases/`는 63폴더 · 419파일(`index.json` 63 · `stepN.md` 356)이다. step 366개 · 리뷰 기록 113회. `index.json` 63개를 합치면 256,817바이트다. `project` 값은 전부 `claude-harness`이고, 폴더 이름과 `phase` 값이 63개 모두 같다.
- 안 끝난 묶음은 셋이다: `outcome-eval`(2/17) · `wgd`(6/8, blocked 2) · `ask`(5개 중 2개가 허용 밖 값 `dropped`). 지시문에 없던 `ask`도 현황에서 「3/5 진행 중」으로 나온다.
- `docs/`(변경 이력 제외)에서 `phases/`를 말하는 줄은 99개다. 지난 기록이라 고치지 않는다.
- `phases/`를 읽는 코드는 다섯이다. 임시 복제본에서 생명주기를 한 바퀴 돌린 결과다. 오류로 멈춘 곳은 없다.

| 읽는 곳 | 지금 main | main을 비운 새 브랜치 | 작업 중 1/2 | 다 끝남 | 마무리로 지움 |
|---|---|---|---|---|---|
| 트랙 현황 `conductor/scripts/tracks_status.py:92` | ⛔ wgd 6/8 | — | ◆ 1/2 | — | — |
| 상태줄 `dotfiles/claude/statusline-sdd.py:77` | wgd 6/8 | 없음 | 1/2 | 없음 | 없음 |
| 하루 마감 `scripts/daily-hub/daily_hub.py:125` | 옛 셋 · 막힘 2 | 없음 | 1/2 | 없음 | 없음 |
| 상태판 harness-studio `seat/seat.py:2482`(2026-12-19 dotfiles/로 옮김, ADR-075) | 설계 중 | 설계 중 | 1/2 | 2/2 | **설계 중** |
| 판정 기록 훅 `hooks/hypothesis-gate.sh:86` | 실행 안 함(코드 읽음): 안 끝난 묶음 셋이 늘 후보 | 후보 없음 → `null` | 그 묶음 | `null` | `null` |

- 상태판만 틀린 말을 한다. 만들고 지운 파일은 갈라진 지점과 비교하면 변경 0이라, 마무리 중인 트랙이 「설계 중」으로 보인다(`seat.py:2490-2491`). worktree 정리 후보 판정(`_phases_done`)은 지운 뒤 참이고, 머지된 PR 머리와 HEAD가 같아야 하는 조건이 따로 막는다.
- 이 트랙은 묶음 63개를 함께 지우지만, 자기 묶음이 남아 있는 동안은 자기 묶음만 읽힌다(없는 파일은 건너뛴다, `seat.py:2498-2503`). 자기 묶음까지 지우면 「단계 ?」로 보인다(코드 읽음).
- `phases/`를 읽는 글: 리뷰 `sdd-review/SKILL.md:12,19,40` · 회고 `sdd/references/reflect.md:29` · 재개 `sdd/SKILL.md:66` · 리뷰 에이전트 `agents/code-reviewer.md:35`. 앞의 셋은 지우기 전에 돈다. 리뷰 에이전트는 push 뒤 PR 머리에서 돌 수 있어(`review.md`) 그때는 묶음이 없다. 다음 차례로 step 파일 · 커밋 메시지 · PR 본문을 찾으니 멈추지 않는다.
- 문법 검사(`scripts/syntax-check.sh`)는 step 판정에서도 돈다. 여기에 「phases가 있으면 실패」를 넣으면 작업 중 모든 step이 실패한다. PR 직전 검증(`scripts/local-verify.sh`)은 PR 전에만 돈다.
- `.claude/observations.md`는 플러그인이 정한 이름이다. `harness-gaps`가 쓰고, 주 1회 모으기(`gaps.py:136`)와 `harness-doctor`가 읽는다. 파일이 없으면 빈 목록으로 넘어간다.
- `BACKLOG.md`를 이름으로 가리키는 글은 플러그인 `harness-gaps` · 템플릿 `implementation-patterns.md` · `dotfiles/docs/`에 있다. 모두 「하네스 레포 `BACKLOG.md`」로 쓰고 폴더는 적지 않는다.

### 3. 전체 구조

```mermaid
flowchart LR
  P[계획 커밋<br/>phases 생김] --> I[구현 · 리뷰 · 회고<br/>index.json에 기록]
  I --> A[복사 스크립트<br/>index.json을 데이터 폴더로]
  A --> D[지우는 커밋]
  D --> V[PR 직전 검증<br/>phases가 남으면 실패]
  V --> R[PR · 머지<br/>main에는 phases 없음]
  V -. PR 뒤 고칠 것이 생기면<br/>지운 커밋을 되돌림 .-> I
  A --> H[(harness-data/phases)]
```

### 4. 고른 안과 버린 안

- 생명주기(phases-lifecycle): 계획 때 만들고 마무리 PR 전에 지운다. 주체: 사용자(2026-12-19)
- 옛 묶음(old-bundles): 안 끝난 것까지 63개를 다 옮기고 지운다. 주체: 사용자(2026-12-19). `ask`는 「지금 main에 커밋된 묶음」에 든다
- 숫자 복사(copy-verbatim): `index.json`을 그대로 복사한다. 버린 안: 숫자만 뽑기(뽑는 규칙에서 빠진 값을 잃는다). 주체: 지휘 판정(9-1)
- 규칙 백로그 자리(backlog-place): `docs/BACKLOG.md`로 옮기고 `.claude/observations.md`는 제자리에 둔다. 버린 안: 한 파일로 합치기(다음 회고 때 세는 파일이 새로 생겨 횟수가 끊긴다). 주체: 지휘 판정(9-3)
- 상태판 표시(board-finishing): 이 PR에서 뺀다. 상태판을 `dotfiles/`로 옮기는 다른 트랙이 같이 고친다. 버린 안: 이 트랙이 harness-studio에서 고치기(첫 판정. 그 레포에 파일을 두지 않기로 해 거뒀다) · 두기. 주체: 사용자(2026-12-19, AI 추천 수용)
- 지표 후보 자리(metric-place): 이 레포 `docs/metric-candidates.md`. 버린 안: harness-studio(위와 같은 까닭). 주체: 사용자(2026-12-19, AI 추천 수용)
- 막는 자리(phases-lock): PR 직전 검증(`scripts/local-verify.sh`)이 `phases/`가 남으면 실패한다. 버린 안: 문법 검사(작업 중 step 판정이 매번 실패) · 머지 가드(모든 레포에 걸린다) · 안 막기. 주체: 사용자(2026-12-19, AI 추천 수용, 9-2)
- 가르기(backlog-split): 「10. 상세 설계」 표 그대로. 주체: 사용자(2026-12-19, AI 추천 수용, 9-4)

### 5. 트레이드오프

- 얻는 것: 새 브랜치의 현황이 깨끗하다. 루트에는 지금 모습만 남는다.
- 잃는 것: 데이터 폴더는 이 컴퓨터에만 있고 백업이 없다. 옛 63묶음은 main 이력에 남아 되살릴 수 있다. 앞으로의 묶음은 스쿼시 머지라 main 이력에 없고, PR의 커밋에만 남는다.
- 잃는 것: 상태판을 옮기는 트랙이 끝날 때까지, 마무리 중인 트랙이 상태판에 「설계 중」으로 보인다. 표시만 틀린다.
- 잃는 것: PR을 연 뒤 고칠 것이 생기면 지운 커밋을 되돌리는 걸음이 하나 는다.

### 우리 칸

- 제약: 이 레포에는 테스트를 두지 않는다(ADR-072). 데이터 폴더에 쓰기 전과 규칙 파일을 고치기 전에 지휘 승인을 받는다. sdd의 다른 단계는 고치지 않는다.
- 가정: 데이터 폴더를 읽는 도구는 아직 없다. 확인 방법: 하네스 레포 · harness-studio에서 `harness-data`를 찾는다(harness-studio 0건 확인함, 다른 자리는 모름).
- 비기능 수치: 복사할 양 256,817바이트(잰 값).
- 사람이 볼 것: 👤 생명주기 그림이 의도와 같다 · 👤 옮긴 63개 목록에 빠진 것이 없다 · 👤 가르기 표(「10. 상세 설계」)가 맞다

## 자세히

### 6. 목표와 비목표

#### 목표

- main에서 `phases/`가 없어지고, 63묶음의 `index.json`이 데이터 폴더에 있다.
- sdd 글이 복사 → 지우는 커밋 → PR 순서를 시킨다. 복사는 스크립트가 한다.
- `phases/`가 남은 채 PR로 가면 PR 직전 검증이 막는다(9-2).
- `BACKLOG.md`와 `observations.md`의 행을 가른다.

#### 비목표

- `stepN.md`는 복사하지 않는다. 숫자가 없고 git 이력에 남는다. 다시 볼 조건: 지난 step 글을 찾느라 이력을 뒤진 일이 3번 나오면.
- 상태판을 고치지 않는다. 상태판을 `dotfiles/`로 옮기는 트랙이 맡는다.
- harness-studio · 다른 레포의 main에 이미 있는 `phases/`는 지우지 않는다. 이 트랙 범위 밖이다.
- 데이터 폴더를 읽는 화면 · 통계는 만들지 않는다.
- 지난 `docs/`의 `phases/` 언급은 고치지 않는다.
- `ask`의 허용 밖 값 `dropped`는 고치지 않고 그대로 복사한다.

### 7. 대안 비교

남는 `phases/`를 막는 자리(9-2):

| 안 | 작업 중 step 판정 | 잡는 때 | 걸리는 범위 | 바꿀 곳 |
|---|---|---|---|---|
| A PR 직전 검증 | 영향 없음 | PR 열기 전 | 이 레포 | `scripts/local-verify.sh` |
| B 문법 검사 | 매번 실패한다 | step마다 | 이 레포 | `scripts/syntax-check.sh` |
| C 머지 가드 | 영향 없음 | 머지 때 | 플러그인을 깐 모든 레포 | `pr_merge_ok.py` + 조건을 적은 글들 |
| D 잠그지 않음 | 영향 없음 | 못 잡음 | 없음 | 없음 |

### 8. 상황별 동작

| 이럴 때 | 이렇게 |
|---|---|
| 회고까지 끝나고 PR을 열려 한다 | 복사 스크립트 → `git rm -r phases/<묶음>` 커밋 → push → PR 직전 검증 → PR |
| 복사가 실패한다 | 종료 1. 지우지 않고 멈춘다 |
| 데이터 폴더에 같은 이름이 이미 있다(같은 작업: `docs` 값이 같음) | 덮어쓴다. 되돌려 고친 뒤 다시 복사하는 경우다 |
| 같은 이름이 있는데 다른 작업이다(`docs` 값이 다름) | 덮어쓰지 않고 종료 1. 묶음 이름을 바꾼다 |
| `index.json`이 없거나 깨졌다 | 종료 1, 그 묶음 이름을 보인다 |
| PR을 연 뒤 고칠 것이 생긴다 | 지운 커밋을 `git revert`로 되돌린다 → 수정 step → 다시 복사 → 다시 지운다 |
| 한 트랙이 PR을 여러 개 낸다 | PR마다 묶음을 따로 만들고 그 PR에서 지운다 |
| 병렬 갈래 | 모든 phase를 트랙 브랜치로 합친 뒤 검증 세션이 한 번에 복사하고 지운다 |
| 중간에 세션이 끊긴다 | 묶음이 브랜치에 커밋돼 있어 지금처럼 이어 간다 |

### 테스트 계획

이 레포는 테스트를 두지 않는다(ADR-072). 측정 step에서 실제로 돌려 확인한다.

| AC | Given | When | Then |
|---|---|---|---|
| AC-1 | 이 PR이 머지된 main | `git ls-files phases` 줄 수를 센다 | 0 |
| AC-2 | 지우기 전 63묶음 | 복사 뒤 데이터 폴더와 원본을 바이트로 비교한다 | 63개 있음 · 빠진 것 0 · 다른 것 0 👤 |
| AC-3 | 임시 데이터 폴더에 이름이 같고 `docs`가 다른 파일 | 복사 스크립트를 돌린다 | 종료 1, 있던 파일은 그대로 |
| AC-4 | 깨진 `index.json` | 복사 스크립트를 돌린다 | 종료 1, 묶음 이름이 출력에 |
| AC-5 | `phases/`가 커밋된 임시 복제본 / 지운 복제본 | PR 직전 검증을 돌린다 | 앞은 종료 1이고 체크를 안 올린다 / 뒤는 이 검사를 지나간다 |
| AC-6 | 묶음을 지운 브랜치 | 읽는 곳 다섯을 돌린다 | 오류 0, 옛 묶음 표시 0 |
| AC-7 | 이 트랙의 PR | 커밋 목록을 본다 | 계획 커밋에서 `phases/rot*`이 생기고 PR 전 커밋에서 없어진다 👤 |
| AC-8 | 가르기 전 `BACKLOG.md` 21행 · `observations.md` 열린 7행 · 닫힌 1행 | 가른 뒤 행을 센다 | 합이 그대로이고 빠진 행 0 👤 |

### 9. 열린 질문과 누가 정하나

| # | 정할 것 | 선택지(고르면 생기는 일) | 추천 + 이유 체인 | 근거 파일:줄 | 개인 기록 관련 사실 | 주체 · 이유 |
|---|---|---|---|---|---|---|
| 1 | 무엇을 어디에 복사하나(레포 밖 쓰기 승인) | A `index.json`을 그대로 `~/.claude/harness-data/phases/claude-harness/<묶음>.json` 63개로 / B 숫자만 뽑아 한 파일로 | A: 그대로면 뽑는 규칙을 지금 정하지 않아도 된다 → 나중에 새 숫자가 필요해도 원본이 있다 → 바이트 비교로 빠진 것 0을 증명한다 → 궁극: 잘못 뽑아 되돌릴 수 없이 잃는 숫자가 없다 | `phases/*/index.json` 63개 · 256,817바이트 | 없음 | 지휘 판정(2026-12-19): A. `ask`도 같이 옮기고 지운다 |
| 2 | main에 `phases/`가 다시 들어오는 것을 어떻게 막나 | A PR 직전 검증에 검사 추가 / B 문법 검사 / C 머지 가드 / D 안 막음(「7. 대안 비교」) | A: step 판정을 안 건드린다 → 남아 있으면 `local-test`가 안 붙는다 → 트랙 머지 조건이 안 채워진다 → 궁극: 테스트를 두지 않는 결정(ADR-072)을 지키면서 잊은 지우기를 머지 전에 잡는다. 한계: 사람이 직접 머지하면 못 막는다 | `scripts/local-verify.sh` · `scripts/syntax-check.sh` | 없음 |  사용자(2026-12-19, AI 추천 수용): A |
| 3 | 「규칙 백로그 자리」는 어디인가(지시문에 경로가 없다) | A `docs/BACKLOG.md`로 옮기고, `.claude/observations.md`는 횟수 세는 파일로 제자리에 둔다 / B 둘을 `docs/BACKLOG.md` 하나로 합치고 `observations.md`를 지운다 | A: `observations.md`는 플러그인 세 곳이 그 이름으로 읽고 쓴다 → B로 지우면 다음 회고 때 같은 파일이 새로 생겨 횟수가 1부터 다시 센다 → 궁극: 3회에 승격하는 규칙이 조용히 멈추지 않는다. 파일 이름을 그대로 두면 다른 글 속 「하네스 레포 `BACKLOG.md`」도 안 고친다 | `harness-gaps/SKILL.md:27` · `gaps.py:136` | 없음 | 지휘 판정(2026-12-19): A |
| 4 | 가르기 결과가 맞나(「10. 상세 설계」 표) | 표 그대로 / 옮길 행을 적는다 | 표 그대로: 「무엇을 잰다」가 본체인 행만 지표로 보냈다 | `BACKLOG.md:7-27` · `.claude/observations.md` | 없음 |  사용자(2026-12-19, AI 추천 수용): 표 그대로 |
| 5 | 상태판이 마무리 중인 트랙을 「설계 중」으로 보이는 것을 누가 고치나 | A 이 트랙이 harness-studio PR에 같이 고친다(소유 경로에 `seat/seat.py` 추가) / B 지휘가 다른 트랙에 맡긴다 / C 둔다 | A: 원인이 이 변경이다 → 같은 때 고치면 틀린 표시가 나가는 기간이 없다 → 궁극: 지휘가 머지를 기다리는 트랙을 이제 설계하는 트랙으로 잘못 읽지 않는다. 지운 커밋이 브랜치에 있으면 「마무리」로 보이는 한 갈래를 더한다 | harness-studio `seat/seat.py:2482-2507`(2026-12-19 dotfiles/로 옮김, ADR-075) | 없음 | 지휘 판정(2026-12-19): A. harness-studio PR은 따로 내고 머지는 지휘에 요청한다. 바뀜: 사용자(2026-12-19, AI 추천 수용): B. 이 PR에서 빼고 상태판을 옮기는 트랙이 맡는다 |
| 6 | ADR 번호 | 지휘가 번호를 준다 | ADR을 쓴다: 다른 레포의 sdd 흐름까지 바뀌고, 코드만 보면 왜 지우는지 모른다 | ADR은 073까지 있다 | 없음 | 지휘(2026-12-19): ADR-074 |
| 7 | 지표 후보 9행의 자리(구현 중에 생김) | A 이 레포 `docs/metric-candidates.md` / B harness-studio | A: 같은 PR에 들어간다 → 옮기는 사이 main에서 빠지는 행이 없다 → 궁극: 세던 횟수를 잃지 않는다. harness-studio도 비워 둔다 | `docs/BACKLOG.md:22` | 없음 | 사용자(2026-12-19, AI 추천 수용): A |

## 아주 자세히

### 10. 상세 설계

복사 스크립트 `plugins/claude-harness/skills/sdd/scripts/phases_archive.py <묶음>…`

- 원본은 레포 루트의 `phases/<묶음>/index.json`, 받는 곳은 `<데이터 폴더>/phases/<레포>/<묶음>.json`이다. 내용은 바이트 그대로다.
- 데이터 폴더는 환경 변수 `CLAUDE_HARNESS_DATA`, 없으면 `~/.claude/harness-data`다. 레포 이름은 git 공용 폴더의 부모 폴더 이름이다(worktree에서도 본 레포 이름이 나온다).
- 전부 검사한 뒤에 쓴다. 하나라도 걸리면 아무것도 쓰지 않는다. 쓴 뒤 바이트로 비교한다. 지우지는 않는다.
- 종료 코드: 0 복사 끝 · 1 복사 안 함(없음 · 깨짐 · 같은 이름의 다른 작업) · 2 쓰는 법 · git 오류.

마무리 순서(`ship.md`): 세 줄 요약 · changeset · commit 뒤 → 복사 → `git rm -r -q phases/<묶음>` 커밋 → push → PR 직전 검증 → PR.

PR 직전 검증: `scripts/local-verify.sh`가 공용 스크립트를 부르기 전에 `git ls-files phases`가 비었는지 본다. 남았으면 종료 1이고 `local-test`를 올리지 않는다.

상태판(이 PR 밖, 상태판을 옮기는 트랙의 재료. `seat.py` `track_phase`): 읽을 묶음이 없고, 이 브랜치 커밋에서 같은 `phases/<묶음>/index.json`이 생겼다가 지워졌으면 「마무리」로 보인다. 그 밖은 지금과 같다.

옮길 묶음 63개(9-1): absorb · amf · ana · anl · ask · bdl · cin · ckp · design-flow · efg · efg-2026-12-17 · elf · elq · elq2 · elr · evl-alert · evl-outcome · exp · explain-learn · fep · flow · herdr-seat · hfp-card · hfp-fix · hfp-hooks · hfp-real · hgf · hks · idc · kan · kit-rules · lcd · ledger-fe · local-ci · lrn · lvc · mis · mrg · mrgi-copies · mrgi-dotfiles · mrgi-kits · mrgi-paths · mrgi-seat · opl · opn · outcome-eval · par · pgf · rdl · rqm · rvg · rvp · seat-settings-move · seat-template · slim · test-trim · tpf · tsh · tsw · tut · tv4 · wgd · wrv

각 파일에 든 숫자: step 수 · 상태 · `tdd` · 종류 · 되돌려 보낸 기록(`error_message`) · 막힌 이유 · 리뷰 회차와 지적. 이 트랙 자신의 묶음은 마무리 때 64번째로 들어간다.

가르기 초안(9-4). `BACKLOG.md` 21행:

| 갈 곳 | 행 |
|---|---|
| 규칙 백로그 14 | `review-code` 병렬 리뷰 · `build-rules` · `security-scan` · `oncall-agent` · `review-{task}.json` 계약 · `testing-patterns.md` · `implementation-patterns.md` 7번째 · 세션 handoff 규약 · 다른 모델 교차 리뷰 · `harness-score` Sanity 단계 · step `model` 기본값 · 운영 DB 가드 · 조사 전 HEAD 비교 · 레포 전용 검증 스킬 |
| 지표 후보 7 | `improve-token-efficiency`(월 비용) · `evals/` 러너(안 불린 스킬 수) · 품질 골든셋(산출물 점수) · `InstructionsLoaded` 계측(실린 지침 크기) · `harness-gaps` 상시 관찰 훅(놓친 반복 수) · 안 쓰는 스킬 · MCP 검사(30일 호출 수) · 차단 · 허용 기록(막힌 명령 수) |

- 「레포 전용 검증 스킬」 행은 세는 곳이 `phases/*/index.json`이다. 데이터 폴더 경로로 고친다. 지금 63묶음에서 세면 0건이다.

`.claude/observations.md` 열린 7행:

| 갈 곳 | 행 |
|---|---|
| 세는 파일에 남김 5 | 서브에이전트 위임 충돌(2) · `tdd: false` 판정 BASE 없음(1) · 보고할 곳 이름 어긋남(2) · `git commit -am`에 상태 파일이 섞임(1) · 측정 에이전트 오염(1) |
| 지표 후보 2 | 세션 사이 메시지 보류 · 만료(3) · 위험 명령 훅 오탐(2) |

- 닫힌 1행은 세는 파일에 그대로 둔다. 막는 장치로 적힌 `hooks/tests/adr-prefix.sh`는 ADR-072로 지워져, 장치 없음으로 고쳐 적는다.
- 메시지 보류 · 만료 행은 이미 3회라 승격을 판정할 때다. 지표로 보내면 그 판정은 지표를 정할 때 한다.

### 11. 공통 관심사

- 개인정보: 복사한 파일은 이 컴퓨터 밖으로 나가지 않는다. 레포에는 새 개인정보가 들지 않는다.
- 운영: 복사는 묶음마다 파일 하나라 병렬 트랙끼리 부딪치지 않는다.
- 비용: 모델 호출이 없다.

### 12. 배포와 롤백

- 배포: PR 하나(0.89.0)다. 상태판 수정은 다른 트랙의 PR이고 서로 기대지 않는다. 어느 쪽이 먼저 머지돼도 오류가 없다(임시 복제본에서 확인함). 릴리스 전까지 다른 레포의 sdd는 옛 흐름대로 돈다.
- 롤백: 옛 묶음은 `git checkout 17758c53 -- phases`로 되살린다. 흐름은 이 PR을 되돌리면 지금과 같다. 데이터 폴더의 파일은 남아도 읽는 곳이 없다.

# ARCHITECTURE: 하네스 흐름 정리(3c)

기존 구조 그대로다. 바뀌는 층: 없음. 플러그인의 글과, 이미 있는 스크립트만 고친다. (← 확정하면 바뀌는 것 「지키는 장치」)

## 불변 규칙

1. 흐름의 순서를 바꾸지 않는다: 설계 → 계획 → 구현 → 리뷰 → 회고 → PR → (사람이 볼 것) → 머지.
2. 새 훅을 만들지 않는다. 테스트를 만들지 않는다.
3. 플러그인은 개발 쪽 파일을 불러오지 않는다. 플러그인 글에서 개발 쪽 파일을 가리키면 앞에 「하네스 레포」를 붙인다.
4. 같은 규칙은 한 파일에만 쓰고, 다른 글은 그 자리를 가리킨다.
5. 머지 가드가 읽는 본문의 `## ⚠️ Risk Score: N/100` 줄은 꼴도 개수(하나)도 바꾸지 않는다.
6. 리뷰어와 `sdd-review`의 부르는 조건, 「쓴 원칙」 줄은 건드리지 않는다. 5단계 몫이다.

## 코드 지도: 묶음 1

경로는 `plugins/claude-harness/` 아래다. 묶음 2~6의 지도는 그 묶음을 시작할 때 더한다.

| 파일 | 하는 일 | step |
|---|---|---|
| `skills/sdd/references/reflect.md` | 채점과 보정 빼기, 회고 초안 자리, 혼자일 때 묻지 않고 모으기 | 1 · 3 |
| `skills/sdd/references/ship.md` | 복사 빼기, 초안을 본문으로 옮기는 순서, 마무리 멈춤 | 1 · 3 |
| `skills/sdd/scripts/phases_archive.py` | 지운다 | 1 |
| `skills/sdd/references/design.md` | 세트 목록에서 회고 빼기, 혼자일 때 착수 질문을 계획 승인으로 모으기 | 1 · 3 |
| `skills/harness-gaps/SKILL.md` | 회고 순서를 옮겨 적은 줄 | 1 |
| `templates/CLAUDE.md.tmpl` · `templates/.claude/references/track-brief.md` | 회고의 자리를 말하는 줄 | 1 |
| `skills/pr-write/references/body-template.md` · `skills/pr-write/SKILL.md` · `templates/.github/PULL_REQUEST_TEMPLATE.md` | 본문의 새 칸 넷 | 2 |
| `skills/sdd-review/SKILL.md` | 회차 기록에 네 칸 남기기(부르는 조건은 그대로) | 2 |
| `skills/sdd/SKILL.md` | 한 줄 흐름, 단계 표, 단계 시작과 끝 줄 | 1 · 3 |
| `skills/sdd-plan/SKILL.md` | 계획 승인 한 번, 스스로 정한 것 목록 | 3 |
| `skills/sdd/references/review.md` · `skills/commit/SKILL.md` | 혼자일 때 리뷰 판정과 커밋에서 따로 묻지 않기 | 3 |
| `skills/sdd/references/implement.md` · `skills/conductor/references/doorbell.md` | 끝 메시지의 「못 본 것」 | 3 |
| 레포 루트 `scripts/local-verify.sh` · `README.md` | 이번 변경으로 틀리게 되는 줄만(지휘 허락) | 1 · 3 |
| `.claude-plugin/plugin.json` · 레포 루트 `.claude-plugin/marketplace.json` | 버전. 검증 세션이 올린다 | 4 |

## 설계 세트를 묶음 사이에 들고 가기

PR마다 세트를 커밋하고, 원격 PR에서 확인한 뒤 지우고 머지한다. 다음 묶음은 새 브랜치에서 앞 PR을 번호로 받은 뒤(`git fetch -q origin refs/pull/<번호>/head`) `git checkout <세트 sha> -- docs/plans/flw-2026-12-19`로 되살린다. 그래서 main에는 세트가 들어가지 않는다. 결정 주체: 지휘(ADR-077 D12).

진행 상태는 세트 안 `PROGRESS.md`에 적는다. 새 세션은 그 파일부터 읽는다.

## 배포와 롤백

묶음마다 PR 하나다. 머지 뒤 릴리스는 지휘가 한다. 되돌리기는 그 PR 하나를 되돌린다.

## 코드 지도: 묶음 2

```
머지 명령 → hooks/block-dangerous-bash.sh
  → hooks/lib/pr_merge_ok.py: PR을 한 번 읽는다
      못 읽음 · 규칙 파일 · Risk Score · 「사람이 볼 것」(새로) · 리뷰 체크 · CI 체크
  → 못 채움: 트랙 쪽은 거절, 지휘 자리는 확인 창
```

| 파일 | 바꾸는 것 |
|---|---|
| `hooks/lib/pr_merge_ok.py` | 남은 항목을 세는 조건 하나 |
| `hooks/block-dangerous-bash.sh` | 주석만 |
| `skills/conductor/SKILL.md` · `references/decisions.md` | 조건 이름, 남은 항목이 있을 때의 길 |
| `templates/.claude/references/track-brief.md` · `tracks.md` | 조건 이름 |
| `skills/pr-write/SKILL.md` · `references/risk-score.md` · `references/body-template.md` | 조건 이름, 체크하는 법 |

- 본문을 못 읽으면 막는 쪽으로 틀린다. 묶음 2 앞의 가드도 그랬다(가짜 `gh`로 일곱 경우를 돌려 확인함).
- 가드는 누가 체크했는지 모른다. 글로만 막는다.

## 코드 지도: 묶음 3

```
지휘가 저장소를 봄 → 지시문(본 것 · 사실 · 쓰일 질문) → 트랙
  트랙 → 지휘: 저장소에서 더 알아야 할 것
머지 → 트랙 보고(회고 두세 줄 · 올릴 것 · 설계 가설) → 지휘
  저장소 있음: 대기 줄에 적음 → 세션 닫기 · 작업 폴더 지우기 → 저장소에 쌓임
  저장소 없음: 사실은 시스템 문서 · 설계 가설은 GitHub 이슈
```

경로는 `plugins/claude-harness/` 아래다. 글만 바뀐다.

| 파일 | 바꾸는 것 |
|---|---|
| `skills/sdd/references/ship.md` | 새 절 「올릴 것」. 칸 다섯과 갈 곳의 정본 |
| `skills/sdd/references/design.md` | 「가설」 칸에 두 줄, 모자란 사실을 더 청하기 |
| `skills/sdd/references/interview.md` | 저장소가 없으면 열린 설계 가설 이슈를 한 번 찾기 |
| `skills/sdd/references/reflect.md` | 넘겨받은 사실과 결과 견주기, 저장소가 없을 때의 끝 |
| `skills/sdd/references/implement.md` | 구현 세션 닫는 때가 지휘의 머지 알림을 받은 때도 든다 |
| `skills/sdd-plan/SKILL.md` | 나눔 모드는 지휘에 묻기 |
| `templates/.claude/references/track-brief.md` | 맥락 칸, 머지 뒤 전체 보고, 회고 두세 줄 |
| `templates/.claude/references/tracks.md` | 작업 폴더를 지우는 때 |
| `skills/conductor/references/session-end.md` | 새 절 「작업의 끝」. 치우는 때와 대기 줄 꼴의 정본 |
| `skills/conductor/SKILL.md` · `dispatch.md` · `doorbell.md` · `decisions.md` · `seat.md` | 여는 조건, 본 것, 연락 줄 셋, 다시 보기, 닫는 때 |

- 저장소마다 다른 것(보는 명령 · 폴더 · 대기 줄 파일)은 적지 않는다. 지휘 자리 문서가 정한다.
- 「가설」 두 줄이 있는지 보는 검사는 5단계다. 그때까지는 글만이다.

## 코드 지도: 묶음 4

```
설계서(확정) → docs_copy.py → PRD의 복사 자리
             → 검증 세션이 나머지 칸을 씀 → docs_copy.py --stamp → 세 장 머리의 지문
계획을 시작할 때 · 리뷰를 시작할 때 → gate.py
  열린 「정할 것」(있던 것) · 복사한 칸이 같은가 · 지문이 같은가
  → 걸림: 종료 2, 고치는 법을 낸다   → 옛 꼴 · 설계서 없음: 막지 않는다
```

경로는 `plugins/claude-harness/` 아래다.

| 파일 | 바꾸는 것 |
|---|---|
| `skills/sdd/scripts/docs_copy.py` | 새 파일. 복사와 지문 |
| `skills/sdd/scripts/gate.py` | 견주기 둘 |
| `skills/sdd/references/design.md` · `interview.md` | 설계서 틀, 세 장의 칸, 복사하는 순서 |
| `skills/sdd-plan/SKILL.md` | step이 읽는 칸, 관문이 막았을 때 |
| `skills/sdd-review/SKILL.md` · `agents/test-writer.md` · `skills/pr-write/references/body-template.md` | 수용 조건의 두 꼴, 리뷰 때 관문 한 번 더 |
| `skills/conductor/references/decisions.md` · `README.md` | 관문의 설명(틀리게 되는 줄만) |

- 스크립트는 설계서를 쓰지 않는다. PRD에서는 복사 표시 안만, 세 장에서는 지문 줄만 바꾼다.
- 이 작업의 설계서는 설계서 틀의 칸이 없는 옛 꼴이다. 그래서 이 세트는 옛 법대로 끝내고, 새 꼴은 다른 실제 세트로 확인한다.

## 코드 지도: 묶음 5

```
설계서 초안 → 큰 결정이 들었나(기준 D19) → 들었으면 design-reviewer(확정 전, 장부의 고른 묶음과 같이)
   → 질문은 「9. 열린 질문」으로 → 확정 → 세 장을 씀 → design-reviewer(세 장 뒤, 고쳐 쓴 줄만) → 지문
계획: 설계서의 「장부 묶음」 줄 → step의 「읽어야 할 파일」과 「멈춤」 줄
첫 넘김: 구현 세션이 이해한 바 세 줄 → 검증 세션이 맞다고 답함 → 코드
회고: 바뀐 결정 → 같은 PR에서 장부를 고침
```

경로는 `plugins/claude-harness/` 아래다.

| 파일 | 바꾸는 것 |
|---|---|
| `agents/design-reviewer.md` | 새 파일. 설계서를 읽고 질문만 낸다. 읽기 전용 |
| `agents/ledger-reviewer.md` · `README.md`(레포 루트) | 부르는 때: 장부를 처음 쓰거나 고칠 때만 |
| `skills/sdd/references/design.md` | 부르는 기준 · 확정 전 · 세 장 뒤. 순서 4의 장부 채점을 바꾼다 |
| `skills/sdd/references/interview.md` | 고른 장부 묶음 이름을 설계서 「맥락」에 남긴다 |
| `skills/sdd-plan/SKILL.md` | step에 장부 묶음과 「멈춤」 줄. 혼자면 이해한 바를 계획 승인 때 보인다 |
| `skills/sdd/references/implement.md` · `skills/conductor/references/doorbell.md` | 첫 넘김 뒤의 세 줄과 답, 첫 파일을 쓰기 전에 장부 읽기 |
| `skills/sdd/references/reflect.md` | 넣을 곳에 장부 |
| `templates/stacks/fe/ledger/frontend.md` · `be/ledger/backend.md` · `backend-data.md` · `backend-ops.md` | 「방금 실렸으면」 줄 |
| `skills/pr-write/references/body-template.md` | 「배포 뒤 볼 것」이 운영 장부의 기준과 알림을 가리킨다 |
| `skills/conductor/references/session-end.md` | 올릴 것을 받을 때마다 진행 기록 파일에 적는다 |

### 부르는 기준을 시험한 값 (2026-12-19)

이 레포의 지난 설계서 24개에서 요약과 결정만 뽑아, 서로 모르는 에이전트 둘(sonnet)이 글만 읽고 갈랐다. 표본이 적어 체감치다.

| 문장 | 설계서 | 부름(둘) | 답이 다른 것 |
|---|---|---|---|
| 지금 문장 | 첫 12개 | 8 · 5 | 3 |
| 낱말마다 넓게 풀기 | 첫 12개 | 9 · 8 | 1 |
| 위에 「애매하면 부른다」를 더함 | 처음 보는 12개 | 10 · 11 | 1 |
| 되돌리기 어려운 것만 | 첫 12개 | 5 · 8 | 3 |
| 되돌리기 어려운 것만 | 처음 보는 12개 | 7 · 7 | 0 |
| 완성된 글(위 + 「애매하면 부른다」) | 또 다른 처음 보는 12개 | 4 · 3 | 1 |

- 24개가 모두 도구를 만드는 설계서다. 제품 프로젝트의 설계서로는 재지 않았다.
- 검토 한 번: 실제 설계서(약 21KB)에 빈틈 셋을 넣고 초안 글로 시험했다. opus는 34,871 토큰 · 도구 2번, sonnet은 36,479 토큰 · 도구 2번이다. 둘 다 셋 중 둘(칸끼리 부딪힘 · 못 읽을 때)을 물었고, 설정이 저장소 밖을 가리키는 경우는 놓쳤다. 한 번씩만 돌렸다.
- 완성된 에이전트 글로 다시 쟀다(opus, 한 번씩, 에이전트 글을 읽혀 돌림).
  - 빈틈 넷을 넣은 지난 설계서: 넷 다 물음 · 41,438 토큰
  - 손대지 않은 지난 설계서: 질문 다섯 · 40,076 토큰
  - 뜻을 두 줄 바꾼 세 장: 두 줄을 다 짚고, 원래 있던 차이 하나를 더 찾음 · 54,237 토큰

## 코드 지도: 묶음 6

| 파일(`plugins/claude-harness/` 아래) | 하는 일 |
|---|---|
| `docs/learning-level.md` · `docs/learning-lists.md` · `scripts/catalog_card.py` | 이름, 내는 자리 셋, 종류 값, `work`, 첫 줄, 요약 3줄 규칙 빼기 |
| `skills/sdd/references/design.md` · `ship.md` · `reflect.md`, `skills/sdd-plan/SKILL.md` | 내는 때를 세 자리로 |
| `skills/explain/SKILL.md`, `agents/code-reviewer.md` · `root-cause-debugger.md` | 재료를 넘기는 글 |
| `skills/tutorial` · `request-map` · `ledger-audit`의 `SKILL.md` | 카드 줄을 뺀다 |
| `templates/.claude/references/track-brief.md`, `skills/conductor/SKILL.md` · `references/doorbell.md` · `seat.md` | 보고 틀과 지휘 글 |
| `skills/sdd/SKILL.md`, `skills/sdd/references/flow.md`(새 파일), 레포 루트 `README.md` | 흐름 그림과 「만드는 쪽 · 읽는 쪽」 |

글만 고친다. 거르는 기준과 실제로 뽑아 보는 일은 하지 않는다. 뽑는 에이전트와 팀원 PR 입구도 다음 도구 앱으로 미룬다.

### 뽑는 자리

| 지금 | 바꾼 뒤 | 까닭 |
|---|---|---|
| `design` | 설계(`design`) | 설계를 확정하고 시작 관문을 지난 뒤 바로 낸다 |
| `adr` | 설계(`design`)에 합친다 | 같은 결정에서 나와 겹친다 |
| `review` | PR 리뷰(`review`) | 고친 🔴 · 🟡에서 고른다. PR을 만든 뒤에 낸다 |
| `sdd` | PR 리뷰(`review`)에 합친다 | 바뀐 코드가 기대는 기술을 고르는 일이다. 「늘 한 장」은 없앤다 |
| `explain` | 내는 자리가 아니다. PR 리뷰 때 코드를 읽는 법으로 남는다 | 지금도 재료만 넘긴다 |
| `pitfall` | 회고(`retro`, 새 값) | 막힌 지점과 더한 규칙 줄에서 고른다. PR을 만든 뒤에 낸다 |
| `root-cause` | 회고(`retro`)에 합친다 | `sdd` 밖에서 부른 디버거는 내지 않는다 |
| `tutorial` · `request-map` · `ledger-audit` | 뺀다 | 셋 밖의 자리다 |

### 내는 때와 재료

| `source_kind` | 언제 낸다 | 안 낸다 | 작업 요약 | `pr` | 개념 고르는 곳 |
|---|---|---|---|---|---|
| `design` | 설계를 확정하고 시작 관문을 지난 바로 뒤, 한 번 | 버린 안이 있는 기술 선택이 없다 · 설계서가 없다 | 설계서 「1. 한 줄 요약」 | `-` | 고른 안과 버린 안이 갈린 기술 |
| `review` | 마무리에서 PR을 만든 뒤 | 바뀐 코드가 기대는 기술도, 고친 🔴 · 🟡도 없다 | 세 줄 요약 | PR 번호 | 고친 지적이 기대는 기술을 먼저, 남으면 바뀐 코드가 기대는 기술 |
| `retro` | `review` 카드를 볼 차례가 끝난 뒤 | 막힌 지점도 더한 규칙 줄도 없다 · 있어도 기술이 아니라 일의 순서 문제다 | 회고 「막힌 지점」 1 ~ 3줄. 막힌 지점이 없으면 더한 규칙 줄 | PR 번호 | 막힌 지점 · 더한 규칙 줄 · 확정된 버그 원인 |

- 쓰고 보내는 쪽은 지금처럼 작업한 세션이다. 나눔 모드면 검증 세션, 혼자면 그 세션이다.
- 자리마다 최대 한 장이고 0장도 된다. 안 내면 「<종류> 카드 안 냄: <이유>」 한 줄을 남긴다.
- `design` 카드의 결과 줄은 계획 보고에 싣는다. 마무리에서는 `design` 카드를 다시 내지 않는다.
- 열쇠 줄에 `work=<설계 세트 폴더 이름>`을 더한다(`docs/plans/` 아래 이름). 세트가 없으면 `-`다. PR 번호가 없는 설계 카드와 뒤의 카드를 잇는다. 없어도 검사를 통과한다.

새 눈 검토(설치된 `design-reviewer`를 이름으로 부름)가 물은 것과 답. 주체는 트랙이다.

| 물은 것 | 답 |
|---|---|
| 받는 세션이 첫 줄 글자로 가리나 | 가리지 않는다. 지휘가 저장소의 글을 찾아봤다 |
| 막힌 지점에 명령 출력이 섞여 있으면 | 무엇이 막혔는지만 쓰고 명령 출력은 옮기지 않는다. 지금 보안 규칙을 세 자리에 똑같이 건다 |
| 설계 카드 「한 번」의 단위 | 작업마다 한 번이다. 사람이 설계를 확정하고 세 장의 관문을 처음 지난 때만 낸다. 계획 · 리뷰의 관문, 세트를 되살린 다음 PR에서는 내지 않는다. 낸 뒤 고른 안이 바뀌어도 다시 내지 않는다. 바뀐 결정은 PR 「결정 기록」에 남는다 |
| 막힌 지점은 없고 규칙 줄만 있으면 | 낸다. 작업 요약은 더한 규칙 줄이다 |
| PR이 없는 작업 | 마무리 보고를 쓸 때 내고 `pr`은 `-`다 |
| 고친 리뷰 지적이 `review`와 `retro`에 다 걸리면 | `review`가 맡는다. `retro`는 리뷰에서 고친 지적을 다시 고르지 않는다 |
| 설계 카드의 결과 줄은 어디에 | 혼자면 계획 승인 화면, 나눔 모드면 지휘에 보내는 계획 보고와 끝 보고의 「카탈로그」 칸 |

### 기계가 읽는 이름

| 이름 | 바꾸나 | 바꾸면 깨지는 곳 |
|---|---|---|
| 파일 `docs/learning-level.md` · `docs/learning-lists.md` | 안 바꾼다 | 이미 깔린 레포의 `track-brief.md` 사본, `catalog_card.py`, `evals/README.md`의 명령, `evals/baseline.json` |
| `source_kind` 값 | `design` · `review`는 그대로, `retro`를 더한다. 나머지는 새로 내지 않는다 | 쌓인 카드는 옛 값을 가진다. 고치지 않는다. 검사는 목록 밖 값도 통과시킨다 |
| `catalog_card.py`의 「`sdd`면 요약 3줄」 | 뺀다 | 없음. 옛 카드도 1 ~ 3줄 안이다 |
| 보내는 글의 첫 줄 「학습 카드 — …」 | 「카탈로그 — …」 | 받는 세션이 이 글자로 가리는지 모름 |
| `열쇠` 줄 · `card:` 출력 · 설정 칸 `secondBrain.*` · 꼬리표 `kind/catalog-entry` | 안 바꾼다 | 이미 카탈로그 이름이거나 사용자에게 안 보인다 |
| 훅 | 해당 없음 | 카드를 읽는 훅이 없다 |

### 그림

- `skills/sdd/SKILL.md`: 작은 흐름 그림 하나. 계획 뒤와 구현 뒤에 점선 「규칙 판정 · 아직 없음」. 단계 표는 안 바꾼다
- `skills/sdd/references/flow.md`(새 파일): 「만드는 쪽 · 읽는 쪽」 표. 흐름을 고칠 때만 읽는다

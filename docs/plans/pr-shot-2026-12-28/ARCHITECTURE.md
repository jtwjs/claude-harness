# ARCHITECTURE: PR에 화면 붙이기
<!-- 설계서 지문: 맨 앞 글=f906deed · 기준선=a17888b1 · 추정 모음=fcee0b04 · 스펙 카드=38741512 · 전체 구조=ada4e779 · 가설=3bd84f29 · 간단히=e06dec5f · 한 줄 요약=ac3fe54d · 문제=13d72466 · 맥락=5dafa49b · 고른 안과 버린 안=82ca634f · 트레이드오프=601fa0e2 · 우리 칸=bbc99300 · 자세히=6025240d · 목표와 비목표=ee024b17 · 대안 비교=63dd6116 · 상황별 동작=a3abd18b · 테스트 계획=7e7dc0ed · 열린 질문과 누가 정하나=2bb078d3 · 아주 자세히=d9d5794a · 상세 설계=71f88c4a · 공통 관심사=a5481aad · 배포와 롤백=47fb6501 -->

## 개요

- 글과 틀만 바뀐다. 훅 · 스크립트 · 머지 가드는 그대로다 (← 우리 칸)
- 새 글 한 장이 찍고 붙이는 법의 정본이다. 다른 글은 때와 자리만 적고 그 글을 가리킨다 (← 10. 상세 설계)

## 계층 배치

```mermaid
flowchart TD
  IM["implement.md<br/>「전」을 찍는 때"] --> S["새 글 screenshots.md<br/>써 보기 · 찍기 · 열어 보기 · 붙이기 · 확인하기"]
  RV["review.md 「실제 동작」<br/>「후」를 찍는 때"] --> S
  DR["design-reconcile.md<br/>찍은 그림을 다시 쓰기"] --> S
  PW["pr-write 4.8단계<br/>붙이는 때"] --> S
  S --> BR["레포의 browser-check.md<br/>무엇을 눌러도 되나"]
```

| 글 | 맡는 것 |
|---|---|
| `skills/pr-write/references/screenshots.md`(새 글) | 써 보고 찍고 붙이는 법 전부 |
| `skills/pr-write/SKILL.md` 4.8 · 5 · 6단계, `references/body-template.md`, PR 틀 | 표의 꼴과 붙이는 때 |
| `skills/sdd/references/`의 implement · interview · review · design-reconcile | 「전」과 「후」를 찍는 때 |
| `templates/stacks/fe/rules/browser-check.md` | 어떤 도구로, 무엇을 눌러도 되나 |
| `skills/conductor/references/`의 seat · doorbell, `templates/.claude/references/`의 track-brief · tracks | 지휘 세션의 이름을 읽는 법 |

## 데이터 흐름

```mermaid
flowchart LR
  A[앱 화면] --> F[".claude/reports/&lt;기능&gt;/<br/>그림 · shots.md"]
  F --> B["PR 본문의 표<br/>그림 경로"]
  B --> G["gh --attach"]
  G --> U["올린 주소로 바뀐 본문"]
```

그림은 컴퓨터에만 두고 커밋하지 않는다. PR에 올린 사본만 남는다 (← 10. 상세 설계)

## 경계 · 의존 방향

- `sdd`의 글이 `pr-write`의 새 글을 가리킨다. 새 글은 `sdd`의 글을 가리키지 않는다 (← 검증 세션)
- 레포에 깔린 브라우저 규칙이 새 글보다 앞선다 (← 8. 상황별 동작)

## 상태 관리 규약

해당 없음. 저장하는 상태가 없다 (← 검증 세션)

## 불변 규칙

- R-1: 머지 가드의 조건과 「사람이 볼 것」을 세는 법을 바꾸지 않는다 (← 우리 칸)
- R-2: 글에 특정 브라우저 도구의 이름을 적지 않는다. 「사용자 지침이 정한 브라우저 도구」로 쓴다 (← 우리 칸). 정한 도구가 없을 때 쓰는 Playwright는 이름을 적는다 (← 4. 고른 안과 버린 안)
- R-3: 그림을 하나씩 열어 보기 전에는 올리는 명령을 부르지 않는다 (← 11. 공통 관심사)
- R-4: `browser-check.md`에는 사용자가 허락한 글자만 넣는다 (← 우리 칸)
- R-5: 찍고 붙이는 법은 새 글 한 장에만 둔다 (← 10. 상세 설계)

## 코드 지도

모두 `plugins/claude-harness/` 아래다.

| 파일 | 이번에 하는 일 |
|---|---|
| `skills/pr-write/references/screenshots.md` | 새로 만든다 |
| `skills/pr-write/SKILL.md` | 4.8단계의 「이미지는 사람이 올린다」를 바꾸고, 5 · 6단계를 맞춘다 |
| `skills/pr-write/references/body-template.md` | 「스크린샷」 표의 자리표시를 바꾼다 |
| `templates/.github/PULL_REQUEST_TEMPLATE.md` | 「끌어다 넣는다」를 바꾼다 |
| `skills/sdd/references/implement.md` | 「전」을 찍는 줄을 더한다 |
| `skills/sdd/references/interview.md` | 「작은 일의 길」에 「전」을 찍는 말을 더한다. 이 길은 구현 글을 읽지 않는다 |
| `skills/sdd/references/review.md` | 「실제 동작」에서 새 글을 가리킨다 |
| `skills/sdd/references/design-reconcile.md` | 「PR에 올리지 않는다」를 빼고, 도구가 안 될 때를 새 글에 맞춘다 |
| `templates/stacks/fe/rules/browser-check.md` | 첫 문단과 `browser-read-only`를 바꾸고, `browser-no-prod`에 장부가 없을 때 여는 로컬 주소를 더한다 |
| `skills/conductor/references/seat.md` · `doorbell.md` | 지휘 이름을 못 박지 않는다 |
| `templates/.claude/references/track-brief.md` · `tracks.md` | 지휘 이름을 채울 자리로 둔다 |

## 요청 하나 따라가기

목록 화면을 고치고 빈 상태를 새로 만드는 PR이다 (← 테스트 계획)

1. 구현 전에 목록을 찍는다: `list-before.png`
2. 리뷰에서 수용 조건을 하나씩 눌러 보고 목록과 빈 상태를 찍는다: `list-after.png` · `empty-after.png`
3. 그림 셋을 하나씩 연다. 가짜 자료이고 깨진 곳이 없다
4. 본문 표에 두 행을 쓴다. 고치기 전에는 빈 상태를 볼 수 없었으므로 그 「전」은 `없음(신규)`이다
5. `gh pr create`에 `--attach`를 세 번 붙인다
6. 본문의 그림 주소 셋을 연다. 셋 다 200이고 `image/`다

## 상세 설계

- 그림 자리: `.claude/reports/<기능>/`. 이름은 `<화면>-before.png` · `<화면>-after.png`이고, 크기별로 더 찍으면 폭을 붙인다. `shots.md`에 그림마다 화면 · 상태 · 크기 · 찍은 커밋 · 자료가 어디 것인지를 한 줄씩 적는다 (← 10. 상세 설계)
- 대표 크기: 디자인 장부에 적힌 화면 크기의 첫째다. 없으면 노트북 폭이다 (← 검증 세션)
- 올릴 수 있는지 보는 법: `gh pr create --help`에 `--attach`가 있고, GitHub Enterprise Server가 아니고, 그 레포에 쓰기 권한이 있다 (← 맥락)
- 공개인지 보는 법: `gh repo view --json isPrivate -q .isPrivate`의 출력이 `true`일 때만 비공개다. 리뷰 글이 이미 쓰는 법이다 (← 8. 상황별 동작)
- 열리는지 보는 법: 본문을 HTML로 받아 그림 주소를 연다. 비공개 레포의 올린 주소는 로그인 없이는 404라서, HTML에 든 서명된 주소를 쓴다 (← 맥락)
- 지휘 이름: 지휘는 `ListAgents` 첫 줄의 자기 이름을 지시문 「보고할 곳」에 적는다. `offline`이 아닌 다른 세션이 같은 이름을 쓸 때만 멈추고 사용자에게 `/rename`을 보인다. 트랙이 열린 동안에는 이름을 바꾸지 않는다 (← 10. 상세 설계). 트랙은 그 칸의 이름으로 보낸다 (← 검증 세션)

## 공통 관심사

- 보안 · 개인정보: 공개 레포에는 가짜 자료로 찍은 그림만 바로 올린다. 개인정보나 비밀값이 보이는 그림은 허락이 있어도 올리지 않는다 (← 8. 상황별 동작)
- 운영: 그림을 못 붙여도 PR은 막히지 않는다. 까닭이 칸에 남는다 (← 4. 고른 안과 버린 안)
- 비용: 화면 PR마다 앱을 띄우고 찍는 시간이 든다 (← 5. 트레이드오프)

## 테스트 전략

- 이 레포의 플러그인에는 테스트가 없다. 모든 step은 `tdd: false`다 (← 검증 세션)
- AC-1 ~ AC-3: 비공개 임시 레포의 작은 화면 PR 하나를 새 맥락 에이전트가 올린다 (← 테스트 계획)
- AC-4 ~ AC-6 · AC-10 ~ AC-12: 새 맥락 에이전트가 새 글만 읽고 상황마다 다음 할 일을 답한다 (← 테스트 계획)
- AC-7: `brief_check.py`를 지휘 설정이 있을 때와 없을 때 돌린다. AC-8 · AC-9: grep으로 찾는다 (← 테스트 계획)

## 배포와 롤백

- 플러그인을 갱신하면 글이 바뀐다. 규칙 틀은 레포를 업그레이드할 때 들어간다. 이미 설치한 레포의 PR 틀은 고치지 않는다 (← 12. 배포와 롤백)
- 되돌리기: PR 하나를 되돌린다. 이미 올린 그림은 지울 수 없다 (← 12. 배포와 롤백)

## 기술 결정

ADR은 쓰지 않는다. 모두 PR 하나로 되돌릴 수 있다 (← 검증 세션)

- 그림을 올리는 길: `gh`의 `--attach`. 올리는 길은 트랙, 못 올릴 때는 사용자(AI 추천 수용) (← 4. 고른 안과 버린 안)
- 써 보고 찍는 때와 도구: 「후」의 때는 트랙, 「전」과 도구는 사용자(AI 추천 수용) (← 4. 고른 안과 버린 안)
- 붙일 화면과 올리기 전 허락: 사용자(AI 추천 수용) (← 4. 고른 안과 버린 안)
- 눌러 보기의 범위: 사용자(AI 추천 수용), 밖의 서비스 조건은 트랙 (← 4. 고른 안과 버린 안)
- 지휘 세션 이름: 지휘 (← 4. 고른 안과 버린 안)

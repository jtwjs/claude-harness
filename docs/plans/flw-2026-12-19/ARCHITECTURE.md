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

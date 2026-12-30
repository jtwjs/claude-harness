# Step 6: gate-words-and-stages

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7 · AC-12
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「상세 설계」의 「게이트의 까닭 낱말」
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: 게이트가 막은 까닭
- plugins/claude-harness/hooks/lib/hook_fail.py: `gate`
- plugins/claude-harness/skills/sdd/scripts/gate.py · tests_pass.py · tests_unchanged.py · plugins/claude-harness/scripts/local_verify.py: 저마다의 `main`
- plugins/claude-harness/records.json

## 의도

- 채우는 수용 조건: AC-7 · AC-12의 게이트 쪽. 덜 끝나서 막은 보통 일과 어긋남을 읽는 쪽이 가르게 한다
- 설계서 「목표」의 「어느 장치가 어느 단계에서 도는지의 목록」도 채운다

## 작업

- 막은 줄(`blocked`)의 `note["detail"]`에 까닭 낱말을 적는다. 둘 이상이면 표의 차례대로 `+`로 잇는다

  | 게이트 | 낱말 | 때 |
  |---|---|---|
  | `gate` | `baseline` · `open` · `differs` | 기준선 줄이 있다 · 열린 「정할 것」이 있다 · 글이 다르다 |
  | `tests-pass` | `failed` | 테스트가 실패했다 |
  | `tests-unchanged` | `changed` | 테스트 파일이 바뀌었다 |
  | `local-verify` | `dirty` · `failed` · `moved` | 커밋 안 한 변경 · 검증 실패 · 검증하는 동안 커밋이나 파일이 바뀜 |

- 낱말은 `detail`이 든 줄에 큰따옴표로 글자 그대로 적는다. 정본 검사가 그 줄에서 낱말을 읽는다. 변수나 다른 줄에 두면 검사가 못 찾는다
- `tests_unchanged.py`의 `main`은 아직 `note`를 안 받는다. 다른 셋과 같은 꼴로 받게 한다
- 막지 않은 줄(`pass` · `skip` · `error`)의 상세는 그대로다. 출력과 종료 코드도 그대로다
- `plugins/claude-harness/records.json`의 훅 기록 `values`에 `detail`을 더하고 일곱 낱말의 뜻을 적는다. 뜻마다 어느 게이트의 것인지 적고, `failed`는 두 게이트가 같이 쓴다고 적는다. `moved`는 `stage_by`의 `moved`와 다르다고 적는다. 상세 칸의 뜻에 「게이트가 막은 줄이면 values의 낱말이고 여럿이면 `+`로 잇는다」를 더한다
- `plugins/claude-harness/records.json`의 맨 위에 새 키 `stages`를 더한다. `records`와 나란히 둔다

  ```json
  "stages": {
    "means": "흐름이 그 장치를 부르는 단계. 여기에 없는 훅은 단계와 상관없이 돈다. 정해진 때이고, 실제로 돈 단계는 줄의 stage 칸이다",
    "gates": {"gate": ["설계", "계획", "리뷰"], "tests-unchanged": ["구현", "리뷰"], "tests-pass": ["구현", "리뷰"], "local-verify": ["마무리"]},
    "kinds": {"판정": ["계획", "리뷰"], "관측": ["회고"]}
  }
  ```

  - `gates`의 이름은 훅 기록 `hook` 칸의 게이트 이름이고, `kinds`의 이름은 규칙 기록의 종류 이름이다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션이 정본 검사에 둘을 더한다: 게이트 넷의 코드에 적힌 낱말과 `values.detail`이 같음 · `stages`의 이름이 게이트 이름과 규칙 기록의 종류에 있고 단계가 여섯 이름임. `python3 scripts/hook-scenes.py --records` 통과
- 장면: 낱말마다 하나 · `gate`에 까닭이 둘일 때 `+`로 이어짐 · 견주다 오류만 나면 상세가 비고 결과가 `error`

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/stage-columns/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 단계를 못 적거나 못 읽거나 틀려도 훅 · 스크립트 · 게이트의 판정과 종료 코드를 바꾸지 않는다(R-1). 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-2). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.

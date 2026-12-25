# Step 2: doctor-frame

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」의 점검 줄 · 「비기능」 · 「수용 조건」의 AC-9
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「요청 하나 따라가기」의 점검 스킬 한 번 · 「불변 규칙」의 R-9 · R-10 · 「상세 설계」의 「점검 스크립트」
- P/skills/harness-doctor/SKILL.md: §10 · §11 · §13(부르는 명령과 종료 코드의 뜻)
- P/scripts/rule_index.py · P/scripts/rule_lay.py · P/skills/harness-init/scripts/seat_check.py · P/skills/harness-doctor/scripts/eval_baseline.py · P/skills/harness-doctor/scripts/score.py: 머리 글과 종료 코드
- P/hooks/weekly-readiness-check.sh: 본 레포 폴더와 날짜 폴더를 찾는 법

## 의도

- 채우는 수용 조건: AC-9의 뼈대. 결과의 꼴 · 종료 코드 · 이미 있는 스크립트 부르기를 먼저 굳힌다
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

새 파일 `P/skills/harness-doctor/scripts/doctor.py`(표준 라이브러리만). 부르는 법: `doctor.py [--model <모델 ID>]`

- 결과 한 줄의 꼴: `Row(mark, no, name, text, where="", fix="", detail=())`
  - `mark`: `🔴` · `⚠️` · `✅` · `확인 못 함`. 여기에 세지 않는 둘(`해당 없음` · `알림`)이 있다. `알림`은 「⚠️ 아님」으로 알리기만 하는 것이다
  - `no`: 점검 스킬의 검사 번호 글자. **번호는 지금 `SKILL.md`의 것을 그대로 쓴다.** 다시 매기지 않는다. 훅과 이미 다른 레포에 깔린 글이 이 번호를 부른다. 8은 비운다. 점수는 14다
  - `detail`: 부른 스크립트가 낸 줄을 그대로 싣는 자리
- 검사는 `check_…(ctx) -> list[Row]` 함수이고, 번호 차례의 목록 하나(`CHECKS`)에 든다. 부르는 쪽이 함수마다 예외를 잡아 그 검사만 `확인 못 함`과 까닭으로 낸다. 나머지는 이어서 돈다. 빈 목록을 돌려준 검사도 `확인 못 함`이다
- 바깥 명령은 함수 하나(`run(cmd, timeout)`)로만 부른다. 제한은 하나에 20초다. 넘기거나 명령이 없으면 `확인 못 함`이다
- `ctx`: 레포 폴더(지금 폴더의 git 최상위. git이 아니면 지금 폴더) · 플러그인 폴더(이 파일의 자리에서 구한다) · `harness.json`을 읽은 값 · 모델 ID
- 시작: `.claude/harness.json`이 없으면 지휘 자리 연결 검사를 먼저 부른다. 지휘 자리면 10번 검사만 하고 「지휘 자리라 연결만 본다」를 낸다. 지휘 자리도 아니면 「하네스 없음」을 내고 종료 2다. `harness.json`이 깨졌으면 0번이 🔴이고, 그 값이 필요한 검사는 `확인 못 함`이다
- 이 step에서 넣는 검사: 10 지휘 자리 연결 · 11 덜기 점검(`--model`이 없으면 `확인 못 함`: 모델 ID 모름) · 13 규칙 검사(`check` · `gaps` · `missing`) · 14 점수. 10 · 11 · 13의 판정은 `SKILL.md`의 표 그대로다
- 14 점수: `score.py <레포> --quiet --json -`로 지금 점수를 받는다. 앞 점수는 본 레포(메인 워크트리)의 `.claude/reports/<날짜>/ai-readiness-score.json` 가운데 날짜가 가장 늦은 것이다. 지금이 낮으면 ⚠️(떨어진 칸 이름과 앞뒤 점수), 같거나 높으면 ✅, 앞 점수가 없으면 `알림`(「견줄 점수 없음」), 앞 점수를 못 읽으면 `알림`(「앞 점수를 못 읽음」과 까닭)이다
- 출력(표준 출력, 이 차례): 검사 줄 → 셈 한 줄 → 먼저 고칠 것 한 줄

  ```text
  ⚠️ 13 규칙 검사 — 알림 2개 (.claude/rules/a.md) · 고치는 법: …
      <detail 줄 그대로>
  검사 13개 · 🔴 0 · ⚠️ 1 · ✅ 9 · 확인 못 함 1 · 해당 없음 3
  먼저 고칠 것: ⚠️ 13 규칙 검사 — …
  ```

  - 「검사 N개」는 돌린 검사 함수의 수, 나머지는 줄 수다. `알림` 줄은 셈에 넣지 않는다
  - 먼저 고칠 것은 첫 🔴, 없으면 첫 ⚠️, 둘 다 없으면 「없음」이다. `확인 못 함`이 있으면 「확인 못 함 N개」를 같은 줄에 붙인다
- 종료 코드: 0 고칠 것 없음(`확인 못 함`이 있어도 0) · 1 🔴나 ⚠️가 있음 · 2 하네스 없음이나 시작하지 못함
- 파일을 쓰지 않는다(화면은 step 5)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- 이 레포에서 돌리면 네 검사의 줄과 셈 · 먼저 고칠 것이 나오고, `git status --short`에 새로 뜨는 것이 없다
- 하네스가 없는 임시 폴더에서 「하네스 없음」과 종료 2다
- 검사 함수 하나를 일부러 예외로 끝나게 하면 그 검사만 `확인 못 함`이고 나머지 줄은 그대로다

## 검증 절차

1. 검증 세션이 위 경우를 돌린다. 가짜 지휘 자리(임시 홈)에서도 한 번 돌린다
2. 가짜 지휘 자리의 결과는 `seat_check.py links`를 직접 돌린 출력 · 종료 코드와 견준다. 지금 점검이 내던 것이 빠지면 안 된다
3. 결과는 검증 세션이 `phases/doctor-script/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지
- 부르는 스크립트의 판정을 `doctor.py`에 다시 쓰지 않는다
- 플러그인 스크립트가 개발 쪽 파일(`scripts/` · `evals/` · `dotfiles/`)을 불러오지 않는다
- `~/.claude` 아래(대화 기록 · 설정)를 읽지 않는다. 스킬이 시키는 플러그인 글은 예외다

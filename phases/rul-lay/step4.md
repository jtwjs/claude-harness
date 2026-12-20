# Step 4: lay-for-real

`kind: "measure"`. 검증 세션이 돈다. 바꿀 파일이 없다.

## 의도

- 채우는 수용 조건: AC-13 · AC-14 · AC-19 · AC-20

## 작업

시험 폴더는 모두 스크래치 아래에 만든다. 작업 폴더 안에는 만들지 않는다.

1. 빈 새 프로젝트: 빈 git 레포에 `claude -p --plugin-dir`로 `/harness-init`을 실제로 돌린다. `every-change.md` · `rule-writing.md` · `secrets.md`가 생기고 `rule_index.py check`가 오류 0인지 본다(AC-20)
2. 옛 판을 깐 프로젝트: 0.97.x 판 템플릿을 깐 kit 사본(id 없음)과 0.99.0 판을 깐 사본(id 있음)을 만든다. 앞의 것은 파일마다, 뒤의 것은 규칙마다 나오는지 본다. 하나는 `/harness-init` 업그레이드 모드를 실제로 돌린다(AC-19)
3. 거절: 권한 파일을 거절한 뒤 같은 버전에서 다시 묻지 않는지 본다(AC-19)
4. 기존 레포: 하네스를 깐 적 없는 공개 레포 하나(React + Vite)를 받아, 그 레포의 명령을 돌리지 않고 견줌만 한다. 새 맥락 에이전트가 `existing-rules.md`만 보고 한다. 넷으로 가른 표가 나오고 대상 레포의 `git status`가 비어 있는지 본다. 가른 것 가운데 몇 줄은 내가 코드를 열어 맞는지 본다(AC-13)
5. 린트가 없는 프로젝트: 장치가 적힌 규칙이 모두 본문에 있는지 센다(AC-14). 린트가 켜진 kit 셋에서는 옮긴 규칙 수를 적는다
6. 계획 판정: 이 phase의 계획을 `rule-judge`에 실제로 한 번 준다(지휘가 청함). 이 레포의 규칙에는 id가 없어서, 스크래치의 사본에 템플릿 규칙을 깔고 부른다

haiku로 도는 시험은 두 번까지다. 넘으면 지휘에 묻는다.

## Acceptance Criteria

- 명령과 출력의 요점이 `index.json`의 `summary`에 있다
- 이 레포와 대상 레포의 `git status`가 시험 전과 같다

## 금지사항

- 사용자의 다른 프로젝트 코드를 시험에 쓰지 않는다
- 실제 기록 폴더(`~/.config/claude-harness/`)에 시험 줄을 쓰지 않는다. `CLAUDE_HARNESS_RULE_LOG`를 스크래치로 준다

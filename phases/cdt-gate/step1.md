# Step 1: short-instruction

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/cdt-2026-12-20/PLAN.md: 「바뀐 결정」
- docs/hook-authoring.md
- plugins/claude-harness/hooks/hypothesis-gate.sh · plugins/claude-harness/hooks/lib/ledger.py
- README.md 127 · 154줄

## 의도

- 지휘 대화에 사람 말마다 붙는 지시문을 줄인다. 집계가 읽는 세 칸만 묻는다
- 테스트 없음(`tdd: false`): ADR-072

## 작업

`hypothesis-gate.sh`

- 판정 지시문의 명령은 `append repo=<이름> hyp=<true|false> rec=<true|false> acc=<true|false>`와, Inbox 답일 때의 ` src=inbox`다
- hyp · rec · acc의 뜻은 지금 문장을 글자 그대로 둔다. 다른 칸의 뜻은 뺀다. 「맡김 한 건으로 보고 … 판정 한 줄을 붙여라」와 괄호 안의 말(사용자 지시를 대체하지 않는다 · 이름 · 원문 · 코드는 적지 않는다)도 그대로 둔다
- 되묻기를 뺀다: `ledger.py state` 호출과 `[가설 요구]` 문구. 그 뒤 쓸 데가 없는 task 계산도 뺀다
- 훅 기록의 결과 칸은 판정을 시킨 때 지금처럼 `off`로 남긴다. 12-24에 앞뒤를 같은 낱말로 센다. 까닭을 주석 한 줄로 쓴다. 결과 `nonhuman` · `noseat` · `ledgerfail`과 상세 칸(`inbox:raw` · `inbox:header`)은 그대로다. `ledger.py`가 없을 때의 `ledgerfail`은 파일이 있는지로 판정한다
- 거르기에 `[Cross-session idle notice]` 꼴을 더한다. 지금의 delivery notice처럼 한 줄 전체가 알림일 때만 거른다. 아래에 사람 글이 붙으면 사람 입력이다
- 머리 주석을 바뀐 동작에 맞춘다

`ledger.py`

- `append`의 필수 칸은 `repo` · `hyp` · `rec` · `acc`다. `task` · `gate` · `diff` · `area` · `why` · `rebut` · `skip`은 선택이다. 빠진 칸은 줄에 쓰지 않는다. `false`나 `null`로 채우지 않는다. 값을 주면 지금과 똑같이 검사하고 똑같이 적는다
- `state` · `hit` · `gate-fix` · `pending-hits` · `pending-gates`는 지우지 않는다. 칸이 빠진 줄이 섞여도 오류 없이 돌아야 한다
- 머리 주석: 필수 칸과 선택 칸, 빠진 칸의 뜻(안 적은 것), 되묻기를 부르는 훅이 없다는 것. 쌓인 줄과 칸의 이름 · 값은 바꾸지 않는다

그 밖

- README.md 127 · 154줄을 바뀐 동작에 맞춘다. `~/.claude/hypothesis-gate.json`은 훅이 더 읽지 않는다
- 버전 0.108.0(`.claude-plugin/marketplace.json` · `.claude/harness.json` · `plugins/claude-harness/.claude-plugin/plugin.json`)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 임시 홈 · 임시 지휘 자리에서 훅을 돌려 나온 지시문의 명령을 그대로(값만 골라) 실행하면 임시 원장에 한 줄이 적힌다. 그 줄에 안 물은 칸이 없다
- 옛 지시문의 명령(열한 칸 + 선택 칸)도 종료 0이고, 줄의 칸이 예전과 같다
- 훅 입력마다 결과: 사람 말 · Inbox 답은 지시문, 멈춤 알림 한 줄은 무출력, 멈춤 알림 아래에 사람 글이 붙으면 지시문, 전달 알림은 지금처럼 무출력
- 지시문 글자 수(전과 후, 같은 경로와 같은 repo로)

## 검증 절차

1. 구현 세션은 위를 돌려 끝 메시지에 출력을 붙인다
2. 검증 세션이 다시 돌리고 `index.json`에 적는다

## 금지사항

- 실제 원장에 쓰지 않는다. `CLAUDE_HYPOTHESIS_LEDGER`와 임시 `HOME`을 쓴다
- 설치된 플러그인과 `~/.claude`를 만지지 않는다
- 다른 훅 · 머지 가드는 고치지 않는다. 새 테스트 파일 · hook 우회 · 유료 호출 · push 금지

# step 12: calc-criteria (계산 · 바깥일 가르는 기준을 글로 정한다)

tdd: false (사유: ADR-072). 근거: 사용자 지시(지휘 경유, 2026-12-22) 「공용 함수형 규칙을 모호하지 않게 고쳐라. 액션과 계산을 가르는 기준을 먼저 강화하라」. 바꿀 파일 셋. 아래 말고 다른 글자는 바꾸지 않는다. 4KB를 넘어도 된다(Q2, 알림 감수).

## 고칠 것

1. `plugins/claude-harness/templates/.claude/rules/functional-programming.md` 머리말 문단(제목 아래 첫 문단) 전체를 아래 글로 바꾼다.

   목표는 바깥일(저장 · 호출 · 시각 · 난수 · 로그)을 없애는 것이 아니라 계산과 떼어 놓는 것이다. 함수가 계산인지 바깥일인지는 이렇게 가른다. 안에서 읽는 바깥 값(시각 · 난수 · 전역 · 설정 · 바뀌는 객체)을 모두 인자로 받게 바꿔도 하는 일이 그대로면 계산이다. 바깥을 바꾸거나(저장 · 발행 · 로그 · 전역 변경) 바깥에 물어야만(조회 · 호출) 일을 할 수 있으면 바깥일이다. 지금 바깥 값을 읽고 있다는 것은 바깥일이라는 근거가 아니다. 둘이 섞였으면 계산을 떼어 낸다. 함수형은 계산 자리의 도구라 다른 자리에 억지로 입히지 않는다. 객체와 함수 사이에서 애매하면 상태를 쥐는지 본다. 쥐면 객체, 안 쥐면 함수다. ⏬ 그래도 애매하거나 어느 층에 둘지 정할 때 `.claude/references/functional-design.md`를 연다. 아래 예외 셋이 걸리는 자리: `data_class` · `feature_envy`는 데이터 타입과 판정 함수를 일부러 뗀 코드에, `referential_opacity`는 바깥일 함수가 바깥 값을 읽는 코드에 걸린다. 계산 함수에는 걸리지 않는다. (냄새 예외 `data_class` · `feature_envy` · `referential_opacity`)

2. 같은 파일 `[calc-no-side-effect]` 줄의 머리 「계산 함수는 전역」을 「계산 함수(가르는 법은 위 문단)는 전역」으로 바꾼다.
3. `plugins/claude-harness/skills/sdd/references/review-criteria.md` 「구조와 성능」 예외 줄 끝의 「파일 머리말 줄에 달린 예외는 그 파일 규칙 전체에 걸린다.」를 「문단 끝에 단 예외는 그 문단이 적은 자리에만 걸린다.」로 바꾼다.
4. `plugins/claude-harness/templates/.claude/rules/rule-writing.md` `code-smells.md` 줄의 「장치 칸이 있으면 그 앞에, 없으면 줄 끝에 단다.」 뒤에 「문단 끝에 예외를 달면 걸리는 자리를 그 문단에 쓴다.」를 붙인다.

## 수용 조건

- `grep -c '인자로 받게 바꿔도 하는 일이 그대로면 계산이다' functional-programming.md` = 1 · `grep -c '가르는 법은 위 문단' functional-programming.md` = 1
- `grep -c '그 문단이 적은 자리에만' review-criteria.md` = 1 · `grep -c '머리말 줄에 달린' review-criteria.md` = 0 · `grep -c '걸리는 자리를 그 문단에' rule-writing.md` = 1
- FP 본문 크기를 `rule_index.py --template ... check` 출력으로 보고(넘으면 바이트 수)
- `bash scripts/syntax-check.sh` 종료 0

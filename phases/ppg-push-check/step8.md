# Step 8: merge-main

## 읽어야 할 파일

- origin/main의 plugins/claude-harness/hooks/identifier-check.sh · hooks/lib/hook-log.sh · hooks/lib/rule_log.py의 머리 글과 `deny`
- plugins/claude-harness/hooks/lib/identifier_check.py의 `words_of` · `shell_strings`

## 의도

- 채우는 수용 조건: AC-1 · AC-4 · AC-16. main(0.100.0)과 합친 판을 만든다

## 작업

1. origin/main을 merge한다. 충돌 다섯 파일: identifier-check.sh · README.md · 버전 셋
   - identifier-check.sh: main이 입력을 `HOOK_INPUT`에 담는다. 우리 쪽의 같은 일을 하는 변수를 따로 두지 않고 그것을 쓴다. 종료 코드는 python 것만 본다는 main의 처리를 지킨다. 훅 있음 · 없음과 까닭 나누기는 우리 것을 지킨다
   - 버전은 0.101.0이다. README의 훅 개수는 합친 뒤의 실제 수로 다시 센다
2. 막은 push가 규칙 기록(rule_log)에 어떻게 남는지 본다. identifier-pre-push는 표준 입력이 훅 JSON이 아니다. 명령 글 · 걸린 글자 · 원격 주소가 기록에 들어가지 않고, 기록이 실패해도 막는 결과가 바뀌지 않아야 한다
3. 줄 끝 주석에 작은따옴표가 하나 있으면(예: `# it's ok`) 셸에 넘기는 글을 못 읽는다. 주석 때문에 낱말을 못 나누는 경우를 고친다. `words_of`를 쓰는 다른 자리의 결과가 바뀌면 안 되니, 바뀌는 자리를 좁힌다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션이 합친 판으로 모든 비교와 실제 세션 확인을 다시 돈다
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 금지사항

- step 3의 금지사항과 같다

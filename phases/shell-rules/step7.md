# Step 7: fix-first-review

첫 리뷰의 지적을 고친다. 6단계의 AC-13은 이 단계와 다시 부른 리뷰가 끝난 뒤에 돈다.

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md: 통째로(훅을 고치는 step)
- docs/plans/plugin-rule-load-2027-01-01/ARCHITECTURE.md: 「불변 규칙」
- .claude/rules/non-obvious-patterns.md: local-path-git-top · local-git-no-private-lines · local-record-after-start
- plugins/claude-harness/hooks/lib/rule_log.py: `segment` · `shell_rules` · `after_compact`
- plugins/claude-harness/records.json: 「다시 실음」 줄

## 의도

- 채우는 수용 조건: AC-2 · AC-3 · AC-4 · AC-7 · AC-23. 세션이 레포를 옮겨 다녀도 맞게 한다

## 작업

- `tdd: false`: 이 레포의 플러그인에는 테스트를 두지 않는다(ADR-072). 장면은 검증 세션이 먼저 써서 커밋했다
- 지적 2fe1b45-1: `segment`가 세션만 보고 레포를 안 본다. 이름이 같은 다른 레포의 규칙을 이미 본 것으로 친다
  - 이미 본 규칙은 줄의 `repo`가 지금 레포의 이름과 같은 것만 센다. 「실림」 줄과 「다시 실음」 줄의 `bodies`가 모두 그렇다
  - 구간은 레포와 상관없이 마지막 「다시 실음」 줄에서 새로 시작한다. 대화가 하나라서다
  - 구간의 글자 수(45,000자 상한)도 레포와 상관없이 더한다
  - `after_compact`도 지금 레포의 「실림」 줄만 다시 싣는다
- 지적 2fe1b45-2: 다시 실을 글이 없으면 `after_compact`가 줄을 안 남기고 끝난다. 그러면 구간이 안 나뉘어, 사라진 규칙이 다시 안 보인다
  - 이 세션의 부모에 `RELOAD_REASONS`로 실린 줄이 하나라도 있으면(어느 레포든), 낸 글이 없어도 「다시 실음」 줄을 남긴다. 하네스가 없는 레포에서 압축된 때도 같다
  - 그 줄은 `chars` 0 · `files` 0 · `names` 0 · `bodies` 빈 목록이다. `file` 칸은 넣지 않는다. 아무 글도 내지 않는다
  - 실린 줄이 없으면 지금처럼 아무것도 안 남긴다
  - `records.json`의 「다시 실음」에 이 줄의 뜻을 적는다: 다시 실은 글은 없고 압축만 있었다. `mark` 칸의 설명도 이 줄에 맞춘다
- 정한 사람: 0자 줄은 지휘(추천 수용, 2027-01-01)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 `shr-two-repos*` · `shr-compact-*` · `lcl-bodies-other-repo`가 통과하고, 나머지 `cpt-` · `lcl-` · `shr-` · `acn-` · `rlh-`가 그대로 통과한다

## 검증 절차

1. 검증 세션이 장면을 돌린다. 구현 세션은 돌리지 않는다. 문법 검사는 돌려도 된다
2. 걸리는 시간을 다시 잰다. 가운데 값이 0.2초를 넘으면 멈춘다
3. 결과는 검증 세션이 `phases/shell-rules/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
- 커밋에 사람 이름 · 로컬 경로 · 실제 기록의 글을 넣지 않는다. 부하를 일부러 만들지 않는다
- 유료 실행(모델을 부르는 실행)을 하지 않는다

# Step 1: remove-hypothesis-gate

`tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072). 지우는 step이다.

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/hooks/hypothesis-gate.sh · hooks/lib/ledger.py · bin/harness-judged(지울 것)
- plugins/claude-harness/hooks/lib/prompt_kind.py · hooks/lib/rule_log.py의 `signal`(남는 사용처)
- docs/after-install.md

## 의도

- 지휘 자리의 프롬프트마다 싣던 가설 판정 지시를 없앤다(사용자, 2026-12-26). 이 PR에는 설계 세트가 없어 수용 조건을 여기 적는다: 프롬프트 훅을 돌려도 판정 지시가 나오지 않는다.

## 작업

경로 앞의 `plugins/claude-harness/`는 줄였다.

1. 파일 셋을 `git rm` 한다: `hooks/hypothesis-gate.sh` · `hooks/lib/ledger.py` · `bin/harness-judged`.
2. `hooks/hooks.json`의 `UserPromptSubmit`에서 `hypothesis-gate.sh` 항목만 뺀다. `rule_log.py signal`은 남긴다.
3. `hooks/lib/prompt_kind.py`: 없앤 훅만 쓰던 것을 뺀다.
   - 명령줄 부분(`main` · `if __name__ == "__main__":` · 그것만 쓰는 import)을 지운다.
   - 돌려주는 값을 `0`(거름) · `1`(사람) 둘로 줄인다. plannotator 답은 머리 줄이 있든 없든 `1`이다. `rule_log.py`는 `== 0`만 보므로 결과가 같다.
   - 머리 글에서 없앤 훅의 이름과 3 · 4 설명을 고친다. 거르는 규칙과 그 까닭은 그대로 둔다.
4. `docs/after-install.md`: 「레포 밖 설정」 표의 `hypothesis-ledger.jsonl` 행을 지우고, `conductor.json`을 읽는 것 목록과 「모든 레포에서 도는 훅」 목록에서 `hypothesis-gate`를 뺀다. `conductor-context` 줄의 「둘 다」도 맞춘다.

사용자의 기록 파일(`~/.claude/hypothesis-ledger.jsonl`)을 지우는 코드는 넣지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git grep -nE "hypothesis|harness-judged|[^_]ledger\.py" -- plugins docs scripts` 에서 디버깅 에이전트의 `hypothesis`(일반 낱말) 말고 0줄

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. `python3 scripts/hook-scenes.py`와 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지. 장면은 검증 세션이 이미 커밋했다. 틀렸다고 보면 이유를 보내고 멈춘다.
- 설치된 플러그인 폴더(`~/.claude/plugins/`)를 고치지 않는다. `~/.claude` 아래의 대화 기록 · 원장 · 설정을 읽거나 지우지 않는다.
- 새 테스트를 쓰지 않는다. 버전 파일 셋은 고치지 않는다(검증 세션이 PR 직전에 한다).
- 공개 레포다. 사람 이름 · 홈 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 규칙 파일(`.claude/rules/**` · `CLAUDE.md`)은 고치지 않는다.

# Step 1: drop-home-path-check

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md
- plugins/claude-harness/hooks/lib/identifier_check.py: 머리글 · `Checker` · `check_json_text` · `RAW_GH_TODO` · `main_pre_push` · `check_push_command` · `main`
- plugins/claude-harness/hooks/lib/identifier_session.py: `hook_command` · `main`
- plugins/claude-harness/hooks/identifier-check.sh · plugins/claude-harness/hooks/identifier-pre-push.sh: 머리글

## 의도

이름 검사가 홈 경로를 보지 않게 한다. 목록 낱말 검사는 그대로 둔다(정함: 사용자(AI 추천 수용), 2026-12-25).

- 홈 경로만 든 글 · 커밋은 지나간다
- 목록 낱말이 든 글 · 커밋은 전처럼 막힌다. 알림의 자리와 「목록 N째 줄」도 그대로다

## 작업

1. `identifier_check.py`
   - `Checker`는 낱말 목록만 받는다. 홈 경로를 보는 줄 · `has_home` · `HOME_TAIL_OK` · `redact`의 홈 경로 가림을 지운다
   - `Checker`를 만드는 자리와 `check_push_command` · `main`에서 `home`을 뺀다
   - `--pre-push`의 인자는 `--list <목록> <원격 이름> <원격 URL>`이다. 인자 수와 꼴을 보는 줄도 여기에 맞춘다
   - 머리글에서 `--home <홈>`과 「홈 경로」를 뺀다
   - `RAW_GH_TODO`에서 경로를 상대 경로로 적으라는 말을 뺀다: `진짜 gh 쓰기면 걸린 글자를 고치고, 검색이면 검색 도구로 다시 한다`. 앞 문장은 그대로 둔다
2. `identifier_session.py`: `hook_command`는 `home`을 받지 않고 `--home`을 넣지 않는다. 표시 파일 자리에 쓰는 `HOME`은 그대로 둔다
3. 셸 파일 둘의 머리글에서 홈 경로와 `--home <홈>`을 뺀다
4. 버전 세 곳의 `0.153.0`을 `0.154.0`으로 바꾼다: `.claude-plugin/marketplace.json` · `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude/harness.json`의 `harness.version`

지킬 것

- 본문을 못 읽어 막는 것 · 검사를 끄는 글자 · 감싼 gh 쓰기 · 정해진 꼴 push의 판정을 바꾸지 않는다
- 명령에서 주소와 경로 값을 지우고 보는 것(`check_gh_text`)은 그대로 둔다. 목록 낱말이 경로에 있을 때도 쓰인다
- 새 기능이나 설정을 더하지 않는다. 다른 자리에서 홈 경로만을 위해 있던 코드를 더 찾으면 지우기 전에 알린다

## Acceptance Criteria

- `git grep -nE '홈 경로|has_home|HOME_TAIL_OK|--home([^a-z]|$)' -- plugins/claude-harness/hooks`가 0줄이다
- `bash scripts/syntax-check.sh` 통과
- 이름 검사 장면(`idc-` · `pre-`) 어긋남 0 — 검증 세션이 판정한다
- `tdd: false`(ADR-072. 이 레포는 테스트를 두지 않는다). 장면은 검증 세션이 먼저 커밋했다

## 검증 절차

1. 검증 세션이 장면을 돌리고, 실제 명령으로 앞 판과 견주고, 진짜 git push로 세션 시작 때 넣는 글을 확인한다. 구현 세션은 장면 모음을 돌리지 않는다
2. 검증 세션이 `index.json`에 결과를 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 장면 파일(`scripts/hook-scenes.py`) 수정 금지
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · 스택 틀)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다

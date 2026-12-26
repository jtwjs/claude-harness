# Step 1: move-parsing

`tdd: false`. 이 레포에는 새 테스트를 쓰지 않는다(ADR-072). 확인은 훅 장면과 지난 명령 견주기로 한다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「해석 모듈」
- docs/hook-authoring.md: 훅을 고치기 전에 읽는다. 이 파일은 고치지 않는다
- plugins/claude-harness/hooks/lib/shell_parse.py · plugins/claude-harness/hooks/lib/identifier_check.py 24~420줄 · plugins/claude-harness/hooks/lib/worktree_session.py · plugins/claude-harness/hooks/lib/shared_commit.py 125~150줄
- 아래 「부르는 곳」의 파일

## 의도

- 채우는 수용 조건: AC-9 — 가리기 · 조각 나누기 · 앞에 붙는 낱말 떼기를 한 파일로 모은다. 판정은 하나도 바꾸지 않는다

## 작업

- `plugins/claude-harness/hooks/lib/shell_parse.py`로 옮긴다. 함수 안의 글은 그대로 두고 이름만 아래처럼 한다

  | 옛 자리 | 옛 이름 | 새 이름 |
  |---|---|---|
  | `identifier_check.py` | `ENV_ASSIGN` · `PREFIX_WORDS` · `HEREDOC_WORD` · `mask_quotes` · `_mask` · `segment_spans` · `segments` · `shlex_words` · `words_of` · `strip_prefix` · `git_sub` | 같다 |
  | `identifier_check.py` | `_heredoc_delim` | `heredoc_delim` |
  | `worktree_session.py` | `_split` · `_scan` · `_unclosed_heredoc` · `_subshell_parens` | `split_ops` · `scan_words` · `unclosed_heredoc` · `subshell_parens` |
  | `shared_commit.py` | `commands_only` | 같다 |

- `ENV_ASSIGN`과 이미 있는 `ASSIGN`, `strip_prefix`와 이미 있는 `_strip`은 읽는 법이 다르다. 합치지 않는다. `worktree_session.py`의 `KEYWORDS`는 `shell_parse.py`의 것과 낱말이 같으니 지우고 가져다 쓴다
- `worktree_session.py`에 남기는 것: `pieces` · `_cd_target` · `_redirect_bases` · 변수 풀기. 폴더와 변수 값을 따라가는 일이라 해석이 아니다
- 옛 자리에 이름만 남겨 두는 줄(다시 내보내기)을 두지 않는다. 부르는 곳을 모두 고친다
- 부르는 곳(2026-12-26에 grep으로 셈): `identifier_check.py` 자신 · `worktree_session.py`(`ic.`) · `shared_commit.py`(`ws.ic.`) · `commit_sweep.py` · `worktree_guard.py` · `whole_read.py` 231~236줄(함수 안에서 불러온다. 셸일 때만 불러오는 것을 지킨다) · `worktree_read_first.py` 18 · 19 · 29 · 31줄 · `stage_reread.py` 118~121줄(함수 안에서 불러온다) · `rule_log.py` 571~596줄(함수 안에서 불러온다. 인자 이름 `ic`도 바꾼다). `ic.`은 `git grep -n "ic\."`으로 다시 찾는다
- 주석이 옛 자리를 가리키는 곳: `stage-reread.sh` 8줄 · `worktree-read-first.sh` 8줄 · `var-hangul.sh` 8줄 · `shell_parse.py` 9줄
- 옮긴 뒤 `worktree_session.py`는 `identifier_check.py`를 불러오지 않는다
- `prod_db.py`의 `mask_quotes`와 `var_hangul.py`의 `visible`은 옮기지 않는다. 그 함수 설명 글에 까닭을 한 줄 적는다. 운영 DB는 모듈이 깨져도 판정이 살아야 한다. 한글 알림은 큰따옴표 안을 남겨야 해서 가리는 법이 반대다
- `shell_parse.py` 맨 위 설명을 고친다. 읽는 법이 둘이고 합치지 않는 까닭을 적는다: `mask_quotes`는 못 읽으면 덜 가리고, `runnable`은 못 나누면 None을 낸다. 어느 훅이 무엇을 쓰는지도 적는다. 이 파일은 이 레포의 다른 파일을 불러오지 않는다
- 훅을 하나씩 옮긴다. 하나가 끝날 때마다 `wip:` 커밋을 하나 만든다. 견주기에서 다른 것이 나오면 어느 훅인지 바로 알려는 것이다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포의 `verify.test`다. `verify`에 다른 칸은 없다)
- `git grep -nE "_heredoc_delim|\bic\.|import identifier_check" -- plugins` 결과가 0줄이다
- `git grep -nE "def (mask_quotes|_mask|visible|commands_only|segments|strip_prefix)\(" -- plugins/claude-harness/hooks` 결과가 `shell_parse.py`와, 까닭을 적은 `prod_db.py` · `var_hangul.py`뿐이다
- 지난 셸 명령을 옛 함수와 새 함수에 넣어 결과가 다른 것이 0개다(검증 세션)
- 이 훅들에 걸린 장면이 어긋남 0이다(검증 세션)

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 장면 검사 · 판정 스크립트 · 지난 명령 견주기를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/hook-shell-parse/index.json`에 적는다(성공 `completed` + `summary` · 상한을 넘으면 `error` · 판단 불가면 `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션이 넘기기 전에 고쳐 커밋한다. 구현 세션은 고치지 않는다
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 이름을 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 설치된 플러그인 폴더의 훅을 고치거나 끄지 않는다. 정규식과 막는 범위는 이 step이 적은 것 말고 바꾸지 않는다. 놓치는 꼴을 찾으면 고치지 말고 검증 세션에 보낸다
- 멈춤 조건: 훅 하나의 까닭 못 댄 판정 차이가 두 번째 고침 뒤에도 1개 이상이면 그 훅은 옛 해석으로 되돌리고 `blocked`로 알린다

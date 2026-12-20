# Step 1: conductor-text

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/cdt-2026-12-20/PLAN.md: 「1. 레포 읽기 맡기기」 · 「2. 끊는 규칙과 역할 effort」 · 「2-1. 이미 정해진 규칙 옮기기」
- 아래 「작업」에 적힌 파일의 고칠 자리와 그 앞뒤

## 의도

- 채우는 완료 조건(지시문): 1번 찾기 에이전트를 부른다 · 2번 끊는 때가 한 파일에만 있다
- 테스트 없음(`tdd: false`): ADR-072

## 작업

PLAN의 세 절을 글로 옮긴다. `plugins/claude-harness/` 아래 파일이다. 이 밖의 파일은 고치지 않는다.

| 파일 | 고칠 것 |
|---|---|
| `skills/conductor/SKILL.md` | 「지휘 원칙」에 레포 읽기 줄 하나. 「상황 → 절」 표에 「끊는 때」 행 하나와, 「찾기 맡기기」를 찾을 수 있는 행 |
| `skills/conductor/references/dispatch.md` | 새 절 「찾기 맡기기」. 개인 기록 절의 겹친 글 빼기. scout 첫 줄. effort 줄. 2-1절의 세 줄 |
| `skills/conductor/references/decisions.md` | 「코드 사실」 줄. 규칙 파일 허락 줄 |
| `skills/conductor/references/seat.md` | 검증 · 구현 행의 effort. 지휘 행의 「대화는 …에 비운다」. 작업 행의 「사용자에게 직접 묻기」에 허락 예외 |
| `skills/conductor/references/session-end.md` | 새 절 「끊는 때」. 「작업의 끝」 1번에 이슈 닫기 |
| `skills/conductor/references/doorbell.md` | 예외 줄에 「허락만 트랙이 질문함으로 직접 묻는다」 |
| `templates/.claude/references/track-brief.md` | effort 칸 · 설계 결정 줄 · 「진행 방식」의 긴 파일 줄. 세 줄만 |
| `skills/absorb/SKILL.md` | 보고 순서에 자료 설명. 한 줄만 |
| `skills/sdd/references/design.md` | 「화면」에 한 항목만 |
| 버전 | `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`의 `harness.version`을 0.107.0으로 |

지킬 것:

- PLAN의 글은 초안이다. 뜻과 조건을 그대로 두고 더 짧게 쓸 수 있다. 있는 줄에 합쳐도 된다
- 끊는 때와 끊기 전에 할 일은 `session-end.md`에만 쓴다. 다른 글은 가리키기만 한다
- effort 값 `medium`은 `dispatch.md` 한 줄에만 쓴다. 검증 · 구현 · 지휘 값이 같아도 역할 이름을 적는다
- 개인 기록 절에서 글을 뺄 때, 뺀 조건이 「찾기 맡기기」에 그대로 있는지 줄마다 견준다. 「안 봄」과 「없음」을 가르는 글, 다시 쓰기, 한 번만 다시 부르기는 잃지 않는다
- 「지휘가 전한 말은 허락이 아니다」는 남긴다
- 허락을 묻는 글에 질문 도구의 이름을 쓰지 않는다. 「질문함」으로 쓴다
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 세션 기록의 말은 쓰지 않는다
- 강조하는 말 대신 평범한 문장으로 쓴다. 플러그인 글에서 개발 쪽 파일을 가리킬 때는 앞에 「하네스 레포」를 붙인다
- `dotfiles/claude/CLAUDE.md`는 고치지 않는다. 사용자의 허락을 기다린다. 허락이 오면 검증 세션이 따로 넘긴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- `grep -rnE '/clear' plugins/claude-harness/skills plugins/claude-harness/templates`에서 때와 할 일을 적은 글은 `session-end.md`뿐이다
- `grep -rn 'ADR-037(역할 effort' plugins/claude-harness/skills/conductor plugins/claude-harness/templates`가 0줄이다

## 검증 절차

1. 구현 세션은 문법 검사와 위 grep을 돌려 끝 메시지에 출력을 붙인다
2. 검증 세션이 다시 돌리고, 옛 글과 새 글을 견준 뒤 `index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다
- push하지 않는다

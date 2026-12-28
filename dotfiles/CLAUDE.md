# dotfiles

내 맥의 Claude Code 환경(`~/.claude`)을 다른 맥에서도 그대로 쓰기 위한 동기화 레포. 명령은 `./sync.sh` 하나다.

> ⚠️ 이 파일은 **이 레포에서 일할 때** 읽는 프로젝트 지침이다. 모든 프로젝트에 적용되는 전역 지침은 `claude/CLAUDE.md`(sync.sh가 `~/.claude/CLAUDE.md`로 복사)다. 둘을 섞지 않는다.

## 🔴 CRITICAL — 어기면 사고

- **비밀값 · 회사 식별자를 레포에 넣지 않는다.** 회사 정보는 비공개 레포 `claude-env-private`가 맡는다. sync.sh가 키 모양을 보면 멈춘다(`sync.sh`의 `secret-scan` 표시)
- **홈 절대 경로를 쓰지 않는다.** `__HOME__` 자리표시로 저장한다
- **`.gitignore`는 허용 목록이다.** 새 최상위 파일 · 폴더는 `!/<이름>`을 더해야 커밋된다
- **훅 끄기 금지** (`HUSKY=0` · `core.hooksPath` 바꾸기 등). `--no-verify`는 플러그인 훅이 막는다(`plugins/claude-harness/hooks/deny-patterns.yaml`)
- **PR은 `claude-harness:pr-write` 스킬로 만든다.** `gh pr create`를 직접 부르지 않는다

## 검증

`dotfiles/`의 코드를 바꿨으면 PR 전에 돌린다: `python3 -m unittest discover -s dotfiles/tests -p 'test_*.py'`(sync.sh 테스트와 상태판 테스트). 상태판 테스트의 때는 루트 `CLAUDE.md` 「검증」에 있다 · 문법은 루트 `bash scripts/syntax-check.sh`가 같이 본다

## 구조

- 진입점: `sync.sh` (export → 변경 검사 → pull → import)
- `claude/` → `~/.claude/` · `agents/` → `~/.agents/` · `ccstatusline/` → `~/.config/ccstatusline/`
- 레포에 넣는 범위 · 이유는 [README.md](README.md)

## 결정 기록

아키텍처 결정은 작업하는 동안 레포 루트 `docs/plans/<기능-날짜>/ADR.md`에 쓰고, PR에 남긴다.

## 규칙·참고

- 루트 `.claude/rules/dotfiles-*.md` — **자동 로드.** `paths:`에 걸리는 파일을 만질 때 들어온다
- `dotfiles/docs/implementation-patterns.md` — **자동 로드 안 됨.** 위 규칙이 가리킬 때만 연다
- `dotfiles/docs/observations.md` — 되풀이된 일의 장부(옛 레포 기록)

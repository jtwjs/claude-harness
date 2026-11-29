# claude-harness

Claude Code 플러그인을 만드는 레포다. 마켓플레이스는 `plugins/claude-harness/`만 설치한다.

## 검증

- 전체: `bash hooks/test.sh`
- step 판정: `bash hooks/test.sh --since {since}` (`{since}`는 기준 커밋)

정본은 [.claude/harness.json](.claude/harness.json)의 `verify`다.

## 구조

진입점

- 플러그인: `plugins/claude-harness/hooks/hooks.json`(훅 등록) · `plugins/claude-harness/skills/*/SKILL.md`(스킬) · `plugins/claude-harness/agents/*.md`(에이전트)
- 개발 쪽: `hooks/test.sh`(테스트) · `scripts/release.sh`(릴리스) · `evals/README.md`(eval 실행법)
- 설치 범위: `.claude-plugin/marketplace.json`의 `source`

루트 `hooks/`에는 테스트만 있다. 실제 훅은 `plugins/claude-harness/hooks/`에서 고친다.

의존 방향: 개발 쪽 → 플러그인. 개발 쪽은 플러그인 파일을 읽고 실행한다. 플러그인의 훅과 스크립트는 같은 플러그인 안의 파일만 불러온다(import · source). 설치본에는 개발 쪽 파일이 없어서 그 파일에 기대면 설치한 곳에서 깨진다. 플러그인 글에서 개발 쪽 파일을 가리킬 때는 앞에 「하네스 레포」를 붙인다.

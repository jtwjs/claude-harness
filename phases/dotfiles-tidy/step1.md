# Step 1: context7-remote

`tdd: false` 사유: ADR-072. 설정 값과 글만 바뀐다.

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- dotfiles/claude/mcp-servers.json · dotfiles/README.md · dotfiles/claude/CLAUDE.md

## 의도

- 문서 찾기 연결(context7)을 원격 주소로 바꾼다. 지금 방식은 Node 18에서 켜자마자 죽는다. 이 컴퓨터의 값과 같아져 자동 받기도 풀린다.

## 작업

아래 새 글자 속의 `\``는 백틱 하나다. 역슬래시는 파일에 쓰지 않는다.

1. `dotfiles/claude/mcp-servers.json`을 아래 글자로 바꾼다. sync.sh의 export가 쓰는 꼴(키 정렬 · 2칸 · 끝 줄바꿈)과 바이트까지 같아야 한다.

   ```json
   {
     "context7": {
       "type": "http",
       "url": "https://mcp.context7.com/mcp"
     }
   }
   ```

2. `dotfiles/README.md`
   - 빠른 시작의 `# Node(npx) 필요: …` 줄을 이 줄로 바꾼다: `# Node(npx)는 \`npx skills\`로 스킬을 더 받을 때만 필요하다(설치 방법은 자유, brew · nvm 등)`
   - 표의 `| MCP 서버 context7 | …` 행을 이 행으로 바꾼다: `| MCP 서버 context7(원격 주소, 키 없이 붙는다). 물을 때 라이브러리 번호와 버전을 같이 적으면(예: \`/vercel/next.js\` 15) 라이브러리 찾기를 건너뛴다 | \`claude/mcp-servers.json\` |`
3. `dotfiles/claude/CLAUDE.md`: 「브라우저 일은 Aside로 한다」 줄 바로 앞에 아래 한 줄을 글자 그대로 넣는다. 사용자가 이 줄을 이 파일에 넣는 것을 직접 허락했다(2026-12-26). 다른 줄은 고치지 않는다.

   ```
- **라이브러리 문서는 Context7로 찾는다**: 라이브러리 · 프레임워크 · 외부 API의 쓰는 법이나 설정을 답하거나 그것으로 코드를 쓸 때는, 시키지 않아도 Context7로 지금 문서를 먼저 본다(`resolve-library-id` → `query-docs`). 레포가 쓰는 버전을 같이 넘긴다. 레포 코드만 보면 되는 일에는 부르지 않는다. 질문에 회사 이름 · 내부 코드 · 비밀값을 넣지 않는다. 연결이 안 되면 그렇게 말하고 공식 문서를 본다 (2026-12-26)
   ```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션: 이 컴퓨터의 전역 지침과 `dotfiles/claude/CLAUDE.md`가 `cmp`로 같다
- `git grep -n "context7-mcp" -- dotfiles` 0줄

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. `dotfiles/tests/`와 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`dotfiles/tests/**`) 수정 금지. 테스트가 틀렸다고 보면 이유를 보내고 멈춘다.
- `dotfiles/sync.sh`를 실제 홈에서 돌리지 않는다. `~/.claude` · `~/.agents` · `~/.config` 아래를 고치지 않는다.
- 새 테스트를 쓰지 않는다(ADR-072). 버전 파일 셋은 고치지 않는다(검증 세션이 PR 직전에 한다).
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 쌓기만 하는 기록(`dotfiles/docs/retro/` · `dotfiles/docs/observations.md` · 지난 ADR)은 고치지 않는다.

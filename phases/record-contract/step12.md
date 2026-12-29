# Step 12: flow-reader-place

`tdd: false`(사유: 하네스 레포 ADR-072. 글 한 줄이다).

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/flow.md (통째로)

## 의도

- 글 시험 2회차의 막힘을 고친다. 「받은 사실을 쓴 기록」을 읽는 쪽이 다른 레포라는 것과, 꼴을 바꿀 때 볼 규칙의 자리가 표에 없었다

## 작업

`plugins/claude-harness/skills/sdd/references/flow.md`의 「회고 | 받은 사실을 쓴 기록 한 줄」 행에서 마지막 칸 `harness-studio`를 아래로 바꾼다. 다른 행과 다른 칸은 그대로 둔다.

```
harness-studio(다른 레포 `jtwjs/harness-studio`. 꼴을 바꾸는 규칙은 `records.json`의 `notes`에 있다: 키는 더하기만 한다)
```

한 커밋으로 올린다.

## Acceptance Criteria

- `git diff --numstat`에서 그 파일이 1 / 1이다
- `bash scripts/syntax-check.sh` 통과

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`를 돌리지 않는다(`--records`도 같다).
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/record-contract/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-1). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 새 main을 받다가 이 파일들이 충돌하면 풀지 않고 알린다. 다른 트랙도 고칠 수 있다.

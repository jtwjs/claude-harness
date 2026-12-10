# Step 5: page-api-return-type

## 읽어야 할 파일

- CLAUDE.md, `docs/tpf-2026-12-10/PRD.md`(AC-9)
- `plugins/claude-harness/skills/tutorial/scripts/page_api.py`(`Mod`의 최상위 정의 읽기 중 function 본문 자리 · `match_close` · `call_arg`의 타입 인자 건너뛰기)
- 검증 세션이 넘긴 테스트 `hooks/tests/tutorial-page-api.sh` 끝의 `page_api_return_type_annotation_skipped`

## 의도

- 채우는 수용 조건: AC-9(실제 환경 사전 확인에서 깨짐) — 반환 타입이 객체 꼴인 function의 본문을 놓쳐 API가 빠지지 않게 한다

## 맥락 (검증 세션이 실제 환경 사전 확인에서 본 것)

견본 앱의 훅 파일에 이런 꼴이 있다(가린 샘플):

```ts
function useImage(fallback: string): {
  edit: () => void
  upload: (file: File) => Promise<void>
} {
  const { mutate } = useUploadMutation()   // 이 줄 아래 본문 전체를 놓쳤다
  ...
}
```

- step 1 구현은 function 본문을 「매개변수 괄호 짝 다음 첫 `{`」로 잡는다. 반환 타입이 `{ … }` 이거나 `Promise<{ … }>` 이면 그 타입의 `{`를 본문으로 잡는다. 그래서 이 훅이 부르는 업로드 API가 빠져, 견본에서 두 페이지(마이 페이지 ↔ 로그인 콜백)의 연관이 사라졌다.
- 아래 규칙으로 고친 시제품(검증 세션 스크래치, 레포에 없음): 테스트 6개 통과, 견본에서 그 연관이 돌아오고 다른 페이지 셈은 그대로였다.

## 작업

1. function 정의의 본문 `{` 자리를 이렇게 찾는다: 매개변수 괄호 짝 다음에 `:`가 오면 반환 타입을 건너뛴다. 반환 타입 안의 `{ … }` · `( … )` · `[ … ]` · `< … >`(`=>`의 `>`는 세지 않음)는 짝째 건너뛴다. 타입 조각을 하나 이상 지난 뒤 처음 만나는 `{`가 본문이다. `|` · `&` · `=>` 뒤에는 다시 타입 조각을 기다린다. `:`가 없으면 지금처럼 첫 `{`다.
2. 다른 규칙과 const · class 정의 꼴은 바꾸지 않는다. 앞 테스트 5개가 그대로 통과해야 한다.

## Acceptance Criteria

- `bash hooks/test.sh --since <step 5 시작 sha>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 글 읽기 한 곳을 고친다
  - 비정상 입력: 해당 없음
  - 실패 경로: 해당 없음
  - 상태 전이: 해당 없음
  - 동시성: 해당 없음
- 그 밖 테스트 이름: `page_api_return_type_annotation_skipped`

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌리고, 견본에 다시 돌려 시제품과 같은 셈인지 본다.
2. 결과는 검증 세션이 `phases/tpf/index.json` step 5에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 견본 레포 이름 · 경로 · 견본 안 이름을 코드 · 주석에 쓰지 않는다. 스킬 글은 고치지 않는다.

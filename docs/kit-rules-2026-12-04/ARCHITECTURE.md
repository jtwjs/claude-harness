# ARCHITECTURE — kit-rules

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(설계서 최종본, 사용자 승인 2026-12-04, 381983b)와 [RULES-DIFF.md](RULES-DIFF.md). 줄 번호는 main 35cfa71 기준이다.
> 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다.

## 개요

- 하네스 코드 구조는 그대로다 — 바뀌는 층: 없음. [루트 CLAUDE.md 「구조」](../../CLAUDE.md#구조) (← 검증 세션)
- 바뀌는 것은 글과 테스트다: 플러그인 규칙 템플릿(`templates/stacks/fe/`) · 스킬 글 · 개발 쪽 테스트(`hooks/tests/adr-prefix.sh` · `hooks/test-map.tsv`) · `docs/design-notes.md` (← 3. 전체 구조)
- 의존 방향은 그대로다. 번호 검사는 개발 쪽 테스트가 플러그인 글을 읽는다. 플러그인은 개발 쪽을 부르지 않는다 (← 검증 세션)
- phase는 `kit-rules` 하나다(PRD 하나 = phase 하나, 사용자 결정으로 한 PR). 나눔 모드라 검증 세션이 테스트 · 판정 · 문서를, 구현 세션이 구현을 맡는다 (← 12. 배포와 롤백)

## 바뀌는 자리

```mermaid
flowchart TB
  subgraph plugin[플러그인]
    R[templates/stacks/fe/<br/>규칙 6 · 팩 1 · 장부 1]:::changed
    S[skills/** 22파일<br/>하네스 레포 붙이기]:::changed
  end
  subgraph dev[개발 쪽]
    T[hooks/tests/adr-prefix.sh<br/>새로 만듦]:::changed
    M[hooks/test-map.tsv @docs]:::changed
    N[docs/design-notes.md §3]:::changed
  end
  K[(stack-kits v0.4.0<br/>읽기만)]
  T -- 읽음 --> S
  T -- 읽음 --> R
  R -. 따라야 할 목록 .-> K
  classDef changed stroke-width:3px
```

## 설치 레포에서 규칙이 만드는 구조 (React · Vite, kit 기준)

규칙 글이 설치 레포에 요구하는 자리다. 하네스 코드가 아니라 규칙 글의 내용이다. 글자는 `RULES-DIFF.md`가 정본이다 (← 6. 목표)

```
src/
  routes/                 TanStack Router 라우트 파일(FSD 밖, 얇게) · routeTree.gen.ts 는 생성물
  app/                    main.tsx · app.tsx · providers/app-providers.tsx · styles/index.css
  pages/<화면>/ui/<화면>-page/<화면>-page.tsx
  features/<행동>/model/  뮤테이션 훅 · 폼 스키마 · 바꾸는 함수
  features/<행동>/api/    쓰기 요청 함수 · 쓰기 MSW 핸들러
  entities/<도메인>/api/  요청 함수 · 계층형 쿼리 키 · queryOptions 팩토리 · 읽기 MSW 핸들러
  shared/api/             생성 타입 다시 내보내기 · createQueryClient
  shared/config/env.ts    zod로 한 번 검사한 환경 변수
  shared/msw/             server.ts · browser.ts(핸들러 없음)
  shared/ui/async-boundary/  AsyncBoundary
  shared/lib/cn.ts        clsx + tailwind-merge
  shared/test/            렌더 헬퍼 등 테스트 전용
```

## 규칙 글 결정 (ADR 조건에 안 맞는 것)

ADR 조건(되돌리기 비싸다 · 코드만 보면 이유를 모른다 · 버린 방법이 있다) 중 하나라도 맞지 않는 결정은 여기 한 줄로 둔다. 기술 결정은 [ADR.md](ADR.md) (← 검증 세션)

- kit-mismatch-screen-file: 페이지 컴포넌트는 `pages/<화면>/ui/<화면>-page/<화면>-page.tsx`, `-screen` 접미사 없음. 하네스 「컴포넌트 폴더」 규칙을 따르면 정해지는 꼴이라 이유가 코드에 있다. 주체: 사용자(2026-12-04) (← 4. 고른 안과 버린 안)
- a11y-lint: `eslint-plugin-jsx-a11y` `flatConfigs.recommended`. 하네스는 「kit에 아직 없음」 줄만. 주체: 사용자(2026-12-04) (← 4. 고른 안과 버린 안)
- kit-mismatch-boundary-default: 하네스 `fsd.md` §5 문장 그대로, kit이 기본 막음으로 바꾼다. 주체: 사용자(AI 추천 수용, 2026-12-04) (← 4. 고른 안과 버린 안)
- query-factory-segment: 쿼리 키 · `queryOptions` 팩토리는 `entities/<도메인>/api/`, §3 `api` 정의를 넓힌다. 주체: 사용자(AI 추천 수용, 2026-12-04) (← 4. 고른 안과 버린 안)
- client-state: 쓰기 전 사다리 · 스토어 자리 · 범위 스토어 · 도메인끼리 · 쓰는 법(`hooks.md` 「상태 공유」). 주체: 사용자(AI 추천 수용, 2026-12-04) (← 4. 고른 안과 버린 안)
- test-render: `shared/test/render.tsx` 헬퍼 하나, `createQueryClient`는 `shared/api`, 부를 때마다 새 클라이언트(재시도 끔), zustand 전역 스토어는 테스트마다 되돌림. 주체: 사용자(AI 추천 수용, 2026-12-04) (← 4. 고른 안과 버린 안)
- invalidation · env · forms: 계층형 키 팩토리 · 접두사 무효화 · `setQueryData` · 낙관적 업데이트는 필요한 곳만 / `shared/config/env.ts` zod 검사 · `VITE_`에 비밀값 금지 / react-hook-form + `zodResolver` · 서버 필드 에러는 `setError`. 주체: 사용자(AI 추천 수용, 2026-12-04) (← 4. 고른 안과 버린 안)
- stale-lines: 13 a · c · d · e 채택, b는 Next 서버 상태로 대체. 주체: 사용자(AI 추천 수용, 2026-12-04) (← 4. 고른 안과 버린 안)

## 경계 규칙 (리뷰가 볼 것)

- 플러그인 글은 개발 쪽 파일을 가리킬 때 앞에 「하네스 레포」를 붙인다(루트 CLAUDE.md 구조 절) (← 검증 세션)
- 날짜 폴더 문서(`docs/*-YYYY-MM-DD/`)는 이 기능 폴더 말고는 고치지 않는다 (← 우리 칸 · 제약)
- 규칙 8파일은 `RULES-DIFF.md`와 같게만 바꾼다. 그 밖의 규칙 줄을 고치지 않는다(AC-11) (← 테스트 계획)

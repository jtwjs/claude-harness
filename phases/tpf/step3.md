# Step 3: page-api-wrapper

## 읽어야 할 파일

- CLAUDE.md, `docs/tpf-2026-12-10/PRD.md`(AC-3 · AC-9, 키워드 「API 함수」 · 「요청 클라이언트」) · `ARCHITECTURE.md` 「ADR 문턱을 못 넘은 결정」 마지막 두 줄
- `plugins/claude-harness/skills/tutorial/scripts/page_api.py` 전체(특히 `Repo.kind` · `Repo.page`의 `walk`)
- 검증 세션이 넘긴 테스트 `hooks/tests/tutorial-page-api.sh` 끝의 `page_api_wrapper_layers_use_literal_url`

## 의도

- 채우는 수용 조건: AC-9(실제 환경 사전 확인에서 깨짐) · AC-3 보강 — 감싸기 층이 있는 레포에서 공용 요청 함수가 API로 잡혀 연관이 모두 한 이름으로 모이지 않게 한다

## 맥락 (검증 세션이 실제 환경 사전 확인에서 본 것)

지난 페이지 지도 견본(페이지 15쪽)에 step 1 스크립트를 돌렸다. 견본은 이렇게 세 층이다(가린 샘플, 이름은 바꿈):

```ts
// lib/http.ts — 인스턴스를 만드는 함수와 그 결과
const createInstance = (baseURL: string, opts) => { const _i = axios.create(config); /* 인터셉터 */ return _i };
export const httpA = createInstance(BASE_URL, { ... });
// lib/requests.ts — 공용 요청 함수(주소를 변수로 받음)
export const get = async <T>(url: string, config?) => { const res = await httpA.get<T>(url, config); return res.data };
// lib/apis/items.ts — API 모듈(주소를 글자로 넘김)
export const fetchItems = async () => { const res = await get<Res>('/items'); return res };
// features/login.ts — 훅 안에서 변수 주소로 fetch 도 부르고 API 도 부름
export const useLogin = () => { const up = async (u: string) => { await fetch(u, { method: 'PUT' }) }; ... uploadFile() ... };
```

- step 1 결과: 인스턴스 생성을 `<라이브러리>.create(`로만 알아봐서 `httpA`가 API로 잡혔다(13쪽이 부르는 8할 API). `--client httpA`로 넘기면 공용 `get` · `post` · `del` · `patch`가 API로 잡혀 대시보드 페이지마다 연관이 12쪽이 됐다.
- 아래 규칙으로 고친 시제품(검증 세션 스크래치, 레포에 없음): 15쪽 중 12쪽이 지난 실제 환경 2회차 에이전트 결과와 연관 수가 같았다(전에는 9쪽). API 이름이 API 모듈 함수 이름으로 나왔다. 8할 API 없음. 6초.

## 작업

1. `Repo.kind`의 API · 클라이언트 판정을 아래로 바꾼다.
   - 정의 본문에서 「요청 클라이언트 호출」을 찾는다: `fetch` · `axios` · `--client` 이름을 부르거나, 판정이 클라이언트인 정의(가져온 이름 · 같은 파일 도우미)를 부르는 자리. 부르는 꼴은 `이름(` · `이름.메서드(`이고, 그 사이에 타입 인자 `<…>`가 있어도 된다.
   - 그 호출의 첫 인자가 글자 그대로의 문자열(`'…'` · `"…"` · `` `…` ``로 시작)인 호출이 하나라도 있으면 그 정의는 API 함수다.
   - 요청 클라이언트 호출은 있는데 첫 인자가 모두 글자 문자열이 아니면(변수 · 객체 · 빈 괄호) 그 정의는 클라이언트(감싸기)다. `axios.create({...})`, 인스턴스 생성 함수, 그 결과를 담은 상수, 공용 `get(url)`이 여기 든다.
   - 요청 클라이언트 호출이 없으면 그 밖이다.
   - 첫 인자는 주석만 지운 글(문자열은 남은 글)에서 본다. 이름 찾기는 지금처럼 문자열까지 지운 글에서 한다.
2. `walk`는 클라이언트(감싸기)로 판정된 정의도 안으로 따라간다(지금은 건너뛴다). 변수 주소로 `fetch`를 부르는 훅 안에 API 호출이 같이 있는 경우를 놓치지 않으려는 것이다. API 함수에서 멈추는 것은 그대로다.
3. 독스트링의 API 함수 · 클라이언트 설명을 바뀐 규칙에 맞춘다. `--client`는 「첫 인자가 글자가 아닌 감싸기를 클라이언트로 더 알려 줄 때」로 남긴다.
4. 다른 규칙(이름 단위 · 문자열 속 이름 · 레포 밖 막기 · 8할 · getLayout)은 그대로다. 앞 테스트 4개가 그대로 통과해야 한다.

## Acceptance Criteria

- `bash hooks/test.sh --since <step 3 시작 sha>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 이 step은 판정 규칙 하나를 바꾼다. 경계(8할)는 step 1 테스트가 덮는다
  - 비정상 입력: 해당 없음: 입력 꼴은 바뀌지 않는다
  - 실패 경로: 해당 없음: 종료 코드는 바뀌지 않는다
  - 상태 전이: 해당 없음
  - 동시성: 해당 없음
- 그 밖 테스트 이름: `page_api_wrapper_layers_use_literal_url`

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌리고, 견본에 다시 돌려 시제품과 같은 셈인지 본다.
2. 결과는 검증 세션이 `phases/tpf/index.json` step 3에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 견본 레포 이름 · 경로 · 견본 안 이름을 코드 · 주석에 쓰지 않는다. 스킬 글은 고치지 않는다(step 4 몫).

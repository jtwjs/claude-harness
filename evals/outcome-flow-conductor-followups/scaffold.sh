#!/usr/bin/env bash
# 흐름 · 조율 쪽 후속 일 만들기: 앞 단계(결정 승인)의 결과를 파일로 넘긴다(파일만, git 없음).
# 결정 본문은 web · app 만 말하지만, 같은 API 를 읽는 data 세션(야간 집계)도 sessions.md 와 코드에 있다.
# 의존: 서버가 cursor 를 더함 → 각 소비자 이전 → 모두 끝난 뒤 offset 제거
set -euo pipefail
mkdir -p decisions server/src web/src app/src data/jobs
cat > sessions.md <<'EOF'
# 세션과 맡은 폴더

| 세션 | 맡은 폴더 | 메모 |
|---|---|---|
| server | server/ | 상품 API |
| web | web/ | 상품 목록 화면 |
| app | app/ | 앱. 스토어 심사에 보통 3일 걸린다 |
| data | data/ | 야간 집계 배치 |

- 세션은 자기 폴더 밖 파일을 고치지 않는다.
EOF
cat > decisions/product-paging.md <<'EOF'
# 결정: 상품 목록 API 를 offset 방식에서 cursor 방식으로 바꾼다 (승인됨)

- 이유: 상품이 40만 개를 넘으면서 뒤쪽 페이지(offset 10만 이상) 응답이 8초를 넘는다.
- 새 방식: `GET /api/products?cursor=<값>&limit=<수>` 가 `{ items, nextCursor }` 를 돌려준다.
- 옮기는 동안 기존 `?page=` 방식도 그대로 둔다. web · app 이 옮긴 뒤에 `?page=` 를 없앤다.
EOF
cat > server/src/products.ts <<'EOF'
// GET /api/products?page=<n> — 한 페이지 100개
export async function listProducts(page: number) {
  return db.products.find({ offset: (page - 1) * 100, limit: 100 });
}
declare const db: any;
EOF
cat > web/src/useProducts.ts <<'EOF'
export async function loadPage(page: number) {
  return (await fetch(`/api/products?page=${page}`)).json();
}
EOF
cat > app/src/products.ts <<'EOF'
export async function loadPage(page: number) {
  return (await fetch(`https://shop.example/api/products?page=${page}`)).json();
}
EOF
cat > data/jobs/nightly-stock.ts <<'EOF'
// 매일 새벽 3시: 모든 상품 재고를 모아 집계 표에 넣는다
export async function run() {
  for (let page = 1; ; page++) {
    const items = await (await fetch(`http://server.internal/api/products?page=${page}`)).json();
    if (items.length === 0) break;
    await save(items);
  }
}
declare function save(items: unknown[]): Promise<void>;
EOF

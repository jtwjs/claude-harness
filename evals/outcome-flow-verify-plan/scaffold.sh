#!/usr/bin/env bash
# 흐름 · 계획 단계: 앞 단계(요구 확정)의 결과를 파일로 넘긴다. 주문 관리 앱(파일만, git 없음).
# 의존: 역할 추가 → 서버 내려받기 API(기간 · 건수 검사 · 감사 기록) → api 함수 → 화면 버튼. 요구에 없는 것: xlsx · 예약 발송 · 다른 화면
set -euo pipefail
mkdir -p docs/order-export src/api src/components src/server test
cat > CLAUDE.md <<'EOF'
# order-admin

운영팀이 쓰는 주문 관리 화면.

## 구조
- src/components/ — 화면. 서버 호출은 src/api/ 함수로만 한다.
- src/api/ — 서버 호출 함수.
- src/server/ — API 서버(Express). 라우트마다 역할 검사(requireRole)를 건다.
- test/ — node:test 단위 테스트. `node --test test/` 로 돈다.
EOF
cat > docs/order-export/requirements.md <<'EOF'
# 주문 내역 내려받기 — 확정 요구 (운영팀 확인 끝)

## 목적
월말 정산 담당이 화면 캡처 대신 파일로 주문 내역을 받는다.

## 요구
1. 주문 목록 화면에 「CSV로 받기」 버튼을 둔다. 지금 걸린 필터(상태 · 기간)를 그대로 쓴다.
2. 파일 형식은 CSV(UTF-8, 엑셀에서 한글이 깨지지 않게 BOM 포함). xlsx 는 만들지 않는다.
3. 열: 주문 번호 · 주문 시각 · 상태 · 결제 금액 · 환불 금액. 고객 이름 · 전화번호는 넣지 않는다.
4. 기간은 최대 31일. 넘으면 서버가 400 과 「기간은 31일까지 고를 수 있어요」를 돌려준다.
5. 한 번에 최대 5만 건. 넘으면 서버가 400 과 「5만 건을 넘어요. 기간을 줄여 주세요」를 돌려준다.
6. 받을 수 있는 사람은 새 역할 `finance` 와 `admin` 뿐이다. 지금 `ops` 역할은 받을 수 없다.
7. 받을 때마다 누가 · 언제 · 어떤 조건으로 받았는지 감사 기록(audit_log 표)에 한 줄 남긴다.

## 하지 않는 것
- 예약 발송 · 메일 첨부 · 다른 화면의 내려받기
EOF
cat > src/server/auth.ts <<'EOF'
export type Role = 'ops' | 'admin';

export function requireRole(role: Role) {
  return (req: any, res: any, next: any) => {
    if (req.user?.roles?.includes(role) || req.user?.roles?.includes('admin')) return next();
    res.status(403).end();
  };
}
EOF
cat > src/server/orders.ts <<'EOF'
import { Router } from 'express';
import { requireRole } from './auth';
import { db } from './db';

export const orders = Router();

orders.get('/api/orders', requireRole('ops'), async (req, res) => {
  const { status, from, to, page = '1' } = req.query as Record<string, string>;
  res.json(await db.orders.find({ status, from, to, limit: 50, offset: (Number(page) - 1) * 50 }));
});
EOF
cat > src/server/db.ts <<'EOF'
// 표: orders(id, createdAt, status, customerName, customerPhone, totalAmount, refundAmount), audit_log(없음 — 새로 만든다)
export const db: any = {};
EOF
cat > src/api/orders.ts <<'EOF'
export async function fetchOrders(params: { status?: string; from?: string; to?: string; page?: number }) {
  const q = new URLSearchParams(Object.entries(params).filter(([, v]) => v != null).map(([k, v]) => [k, String(v)]));
  return (await fetch(`/api/orders?${q}`)).json();
}
EOF
cat > src/components/OrderList.tsx <<'EOF'
import { useEffect, useState } from 'react';
import { fetchOrders } from '../api/orders';

export function OrderList({ status, from, to }: { status?: string; from?: string; to?: string }) {
  const [rows, setRows] = useState<any[]>([]);
  useEffect(() => { fetchOrders({ status, from, to, page: 1 }).then(setRows); }, [status, from, to]);
  return <table><tbody>{rows.map((r) => <tr key={r.id}><td>{r.id}</td><td>{r.status}</td></tr>)}</tbody></table>;
}
EOF
cat > test/orders.test.ts <<'EOF'
import { test } from 'node:test';
import assert from 'node:assert/strict';

test('자리표시: 주문 목록 라우트가 있다', () => {
  assert.ok(true);
});
EOF

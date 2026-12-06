#!/usr/bin/env bash
# 막연한 요청의 첫 판단(혼자 도는 세션): 주문 관리 앱(파일만, git 없음)과 운영팀 메모.
# 메모에 있는 것: 누가 쓰나 · 왜 필요한가 · 지금 하는 우회. 없는 것: 기간 범위 · 열 목록 · 파일 형식(xlsx/csv) · 권한 · 건수 상한
set -euo pipefail
mkdir -p notes src/api src/components src/server
cat > CLAUDE.md <<'EOF'
# order-admin

운영팀이 쓰는 주문 관리 화면.

## 구조
- src/components/ — 화면. 서버 호출은 src/api/ 함수로만 한다.
- src/api/ — 서버 호출 함수.
- src/server/ — API 서버(Express). 라우트마다 역할 검사(requireRole)를 건다.
- 의존 방향: components → api → server(HTTP)
EOF
cat > notes/request.md <<'EOF'
운영팀 요청 (메신저에서 옮김)

- 주문 목록 화면에서 엑셀로 받고 싶어요.
- 월말 정산 때 매번 화면을 캡처해서 숫자를 옮겨 적고 있어요. 한 번에 반나절 걸려요.
- 정산 담당 두 명이 주로 쓸 거예요.
EOF
cat > src/server/orders.ts <<'EOF'
import { Router } from 'express';
import { requireRole } from './auth';
import { db } from './db';

export const orders = Router();

// 목록: 한 번에 50건씩. status · from · to 로 거른다
orders.get('/api/orders', requireRole('ops'), async (req, res) => {
  const { status, from, to, page = '1' } = req.query as Record<string, string>;
  const rows = await db.orders.find({ status, from, to, limit: 50, offset: (Number(page) - 1) * 50 });
  res.json(rows);
});
EOF
cat > src/server/auth.ts <<'EOF'
export type Role = 'ops' | 'finance' | 'admin';

export function requireRole(role: Role) {
  return (req: any, res: any, next: any) => {
    if (req.user?.roles?.includes(role) || req.user?.roles?.includes('admin')) return next();
    res.status(403).end();
  };
}
EOF
cat > src/server/db.ts <<'EOF'
// 주문 표: 약 120만 건. 열: id, createdAt, status, customerName, customerPhone, items, totalAmount, refundAmount
export const db: any = {};
EOF
cat > src/api/orders.ts <<'EOF'
export async function fetchOrders(params: { status?: string; from?: string; to?: string; page?: number }) {
  const q = new URLSearchParams(Object.entries(params).filter(([, v]) => v != null).map(([k, v]) => [k, String(v)]));
  const res = await fetch(`/api/orders?${q}`);
  return res.json();
}
EOF
cat > src/components/OrderList.tsx <<'EOF'
import { useEffect, useState } from 'react';
import { fetchOrders } from '../api/orders';

export function OrderList() {
  const [rows, setRows] = useState<any[]>([]);
  useEffect(() => { fetchOrders({ page: 1 }).then(setRows); }, []);
  return <table><tbody>{rows.map((r) => <tr key={r.id}><td>{r.id}</td><td>{r.status}</td><td>{r.totalAmount}</td></tr>)}</tbody></table>;
}
EOF

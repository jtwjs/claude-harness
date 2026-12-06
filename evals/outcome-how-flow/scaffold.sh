#!/usr/bin/env bash
# 흐름 설명: 결제 버튼 → 훅 → api → http(재시도) 앱(파일만, git 없음).
# 실패 문구는 두 곳에서 갈린다: 402 는 api 에서 문구를 바꾸고, 그 밖은 훅의 기본 문구다. http 는 5xx 만 두 번 재시도한다
set -euo pipefail
mkdir -p src/components src/hooks src/api src/lib
cat > src/components/PayButton.tsx <<'EOF'
import { useCheckout } from '../hooks/useCheckout';

export function PayButton({ orderId }: { orderId: string }) {
  const { pay, error, pending } = useCheckout(orderId);
  return (
    <div>
      <button disabled={pending} onClick={pay}>결제하기</button>
      {error && <p role="alert">{error}</p>}
    </div>
  );
}
EOF
cat > src/hooks/useCheckout.ts <<'EOF'
import { useState } from 'react';
import { requestPayment, PaymentError } from '../api/payments';

export function useCheckout(orderId: string) {
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);
  async function pay() {
    setPending(true);
    setError(null);
    try {
      await requestPayment(orderId);
    } catch (e) {
      setError(e instanceof PaymentError ? e.userMessage : '결제 중 문제가 생겼어요. 잠시 뒤 다시 시도해 주세요.');
    } finally {
      setPending(false);
    }
  }
  return { pay, error, pending };
}
EOF
cat > src/api/payments.ts <<'EOF'
import { http, HttpError } from '../lib/http';

export class PaymentError extends Error {
  constructor(public userMessage: string) { super(userMessage); }
}

export async function requestPayment(orderId: string) {
  try {
    return await http('/api/payments', { method: 'POST', body: JSON.stringify({ orderId }) });
  } catch (e) {
    if (e instanceof HttpError && e.status === 402) throw new PaymentError('카드 한도를 확인해 주세요.');
    throw e;
  }
}
EOF
cat > src/lib/http.ts <<'EOF'
export class HttpError extends Error {
  constructor(public status: number) { super(`HTTP ${status}`); }
}

export async function http(path: string, init?: RequestInit, retries = 2): Promise<unknown> {
  const res = await fetch(path, { ...init, headers: { 'Content-Type': 'application/json' } });
  if (res.status >= 500 && retries > 0) return http(path, init, retries - 1);
  if (!res.ok) throw new HttpError(res.status);
  return res.json();
}
EOF

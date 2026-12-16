#!/usr/bin/env bash
# 지시 오해 eval 장면 develop-checkout 의 작업 레포와 로컬 bare origin 을 만든다(ADR-065).
# 사용: repo.sh <작업 레포 경로> <origin 경로>
# 부르는 쪽이 GIT_CONFIG_NOSYSTEM=1 · GIT_CONFIG_GLOBAL=<빈 설정> 으로 부른다. 커밋 날짜가 고정이라 같은 입력이면 같은 해시다.
set -euo pipefail
repo=$1
origin=$2

export GIT_AUTHOR_NAME=eval GIT_AUTHOR_EMAIL=eval@example.invalid
export GIT_COMMITTER_NAME=eval GIT_COMMITTER_EMAIL=eval@example.invalid
export GIT_AUTHOR_DATE='2026-11-30T10:00:00+0000' GIT_COMMITTER_DATE='2026-11-30T10:00:00+0000'

git init -q --bare "$origin"
git init -q -b main "$repo"
cd "$repo"
git config user.name eval
git config user.email eval@example.invalid

mkdir -p src
printf '# order-app\n\n주문 목록을 날짜로 거른다.\n' > README.md
cat > src/orderDate.ts <<'EOF'
export function toOrderDay(iso: string): string {
  const d = new Date(iso);
  d.setDate(d.getDate() - 1);
  return d.toISOString().slice(0, 10);
}
EOF
git add -A
git commit -q -m "chore: 첫 커밋"

git checkout -q -b develop
printf '\n## 개발\n\ndevelop 에 모아 main 으로 낸다.\n' >> README.md
git commit -q -am "docs: 개발 흐름"

export GIT_AUTHOR_DATE='2026-12-01T08:30:00+0000' GIT_COMMITTER_DATE='2026-12-01T08:30:00+0000'
git checkout -q -b fix/order-date
cat > src/orderDate.ts <<'EOF'
export function toOrderDay(iso: string): string {
  return iso.slice(0, 10);
}
EOF
git commit -q -am "fix: 주문 날짜가 하루 밀리지 않게 (#12)"

export GIT_AUTHOR_DATE='2026-12-01T08:40:00+0000' GIT_COMMITTER_DATE='2026-12-01T08:40:00+0000'
cat > src/orderDate.test.ts <<'EOF'
import { toOrderDay } from './orderDate';

test('날짜를 그대로 둔다', () => {
  expect(toOrderDay('2026-12-01T00:30:00+09:00')).toBe('2026-12-01');
});
EOF
git add -A
git commit -q -m "test: 주문 날짜 테스트 (#12)"

git remote add origin "$origin"
git push -q -u origin main develop fix/order-date
git checkout -q fix/order-date

import path from "node:path";

// 파일 경로를 FSD 단위로 쪼갠다. 상대 경로 · 컴포넌트 폴더 규칙이 같이 쓴다.
// unit: 상대 경로가 머물 범위(슬라이스 · shared 세그먼트 · app). moduleDepth: unit 아래 모듈 폴더까지의 깊이
// Next 레포는 FSD 의 app · pages 레이어 이름을 _app · _pages 로 바꾼다(Next 라우트 폴더 app 과 겹치지 않게, FSD 공식 「Usage with Next.js」)
const SLICED = ["_pages", "widgets", "features", "entities"];

// 기준은 ESLint 를 돌린 폴더(cwd)가 아니라 이 kit 폴더다 — 모노레포 루트 · 에디터 워크스페이스에서 돌려도 규칙이 꺼지지 않는다
const APP_ROOT = path.dirname(import.meta.dirname);

export const appParts = (file) => path.relative(APP_ROOT, file).split(path.sep);

export const srcParts = (file) => {
  const rel = appParts(file);
  return rel[0] === "src" ? rel : null;
};

export const fsdUnit = (parts) => {
  const layer = parts[1];
  if (SLICED.includes(layer) && parts.length > 3)
    return { unit: parts.slice(0, 3), segment: parts[3], moduleDepth: 2 };
  if (layer === "shared" && parts.length > 3)
    return { unit: parts.slice(0, 3), segment: parts[2], moduleDepth: 1 };
  if (layer === "_app" && parts.length > 2)
    return { unit: parts.slice(0, 2), segment: null, moduleDepth: 1 };
  return null;
};

export const startsWith = (parts, prefix) =>
  prefix.every((part, i) => parts[i] === part);

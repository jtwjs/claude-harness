import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // 캐시는 'use cache' 로 표시한 것만(Cache Components). partialPrefetching 은 Next 16 문서가 같이 켜라고 한다
  cacheComponents: true,
  partialPrefetching: true,
};

export default nextConfig;

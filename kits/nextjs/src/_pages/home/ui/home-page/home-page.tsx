import { Suspense } from "react";
import { ArticlesSection } from "../articles-section";

export const HomePage = () => (
  <main className="mx-auto flex max-w-2xl flex-col gap-4 p-8">
    <h1 className="text-2xl font-semibold">기사</h1>
    <Suspense fallback={<p>불러오는 중…</p>}>
      <ArticlesSection />
    </Suspense>
  </main>
);

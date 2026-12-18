"use client";

export default function Error({
  retry,
}: {
  error: unknown;
  retry: () => void;
}) {
  return (
    <main role="alert" className="mx-auto flex max-w-2xl flex-col gap-4 p-8">
      <p>화면을 그리지 못했습니다.</p>
      <button type="button" onClick={retry} className="self-start underline">
        다시 시도
      </button>
    </main>
  );
}

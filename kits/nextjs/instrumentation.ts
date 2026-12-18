// 서버가 요청을 받기 전에 한 번 돈다(Next instrumentation 의 register).
// 환경 값을 여기서 읽어 검사한다 — 첫 요청 때 처음 읽으면, Cache Components 는 정적 셸(200)을 보낸 뒤 터져 화면이 「불러오는 중」에 멈춘다
export async function register() {
  if (process.env.NEXT_RUNTIME === "nodejs") {
    await import("@/shared/config/env");
  }
}

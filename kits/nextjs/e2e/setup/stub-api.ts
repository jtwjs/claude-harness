import { createServer } from "node:http";

// E2E 전용 가짜 백엔드. 서버 컴포넌트의 fetch 는 브라우저를 거치지 않아 page.route 로 못 가로챈다 — 빌드 · 실행 때 API_BASE_URL 을 이 서버로 준다
const PORT = Number(process.env.STUB_API_PORT ?? 4318);
// 스텁 안 된 호출 목록을 돌려주는 경로. e2e/fixtures 가 테스트 끝에 읽어 비어 있지 않으면 실패시킨다
const UNSTUBBED_PATH = "/__stub/unstubbed";

const articles = [
  { id: 1, title: "첫 기사", status: "DRAFT", publishedAt: null },
];
const unstubbed: string[] = [];

createServer((request, response) => {
  if (request.method === "GET" && request.url === "/api/articles") {
    response.writeHead(200, { "Content-Type": "application/json" });
    response.end(JSON.stringify(articles));
    return;
  }
  if (request.method === "GET" && request.url === UNSTUBBED_PATH) {
    response.writeHead(200, { "Content-Type": "application/json" });
    response.end(JSON.stringify(unstubbed));
    return;
  }
  // 스텁 안 한 경로는 200 · {} 대신 501 + 경로로 답한다 — 빈 응답이면 화면이 원인 모를 오류로 깨진다
  const call = `${request.method} ${request.url}`;
  unstubbed.push(call);
  response.writeHead(501, { "Content-Type": "text/plain; charset=utf-8" });
  response.end(`스텁 없음: ${call}`);
}).listen(PORT);

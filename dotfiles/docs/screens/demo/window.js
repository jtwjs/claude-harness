// 창 찍기에 쓰는 작은 도구. 화면의 글은 읽지 않는다
//   osascript -l JavaScript window.js front         앞에 있는 앱의 프로세스 번호
//   osascript -l JavaScript window.js id <pid>      그 프로세스의 창 번호
//   osascript -l JavaScript window.js focus <pid>   그 앱을 앞으로 되돌린다
ObjC.import("AppKit");
ObjC.import("CoreGraphics");
function run(argv) {
  const pid = Number(argv[1]);
  if (argv[0] === "front") return $.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier;
  if (argv[0] === "focus") return $.NSRunningApplication.runningApplicationWithProcessIdentifier(pid).activateWithOptions(2);
  const all = ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly, 0)));
  const mine = all.filter((w) => w.kCGWindowOwnerPID === pid && w.kCGWindowLayer === 0 && w.kCGWindowBounds.Height > 100);
  return mine.length ? mine[0].kCGWindowNumber : "";
}

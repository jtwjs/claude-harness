#!/usr/bin/env bash
# herdr-click 만들기 — 링크를 Ctrl 없이 한 번 클릭해 여는 herdr. 설명은 dotfiles/README.md 「한 번 클릭으로 링크 열기」.
#
# 쓰는 법: bash dotfiles/herdr/click/build.sh   (Apple 칩 맥 전용. git · cargo가 있어야 한다)
#   HERDR_CLICK_SHARE_DIR  만든 파일을 두는 자리 (기본 ~/.local/share/herdr-click)
#   HERDR_CLICK_BIN_DIR    herdr-click 링크를 두는 자리 (기본 ~/.local/bin)
#   CARGO_BUILD_JOBS       동시에 돌릴 빌드 수 (cargo가 읽는다)
# 임시 폴더에서 만들고 끝나면 지운다. 중간에 실패하면 있던 herdr-click을 건드리지 않는다.
set -euo pipefail

VERSION="0.9.5"
COMMIT="2ecf19a92fc3a7fff75b6ce3655ef04f4625ec01"   # 태그 v0.9.5가 가리키는 커밋
ZIG_VERSION="0.16.0"
ZIG_SHA256="b23d70deaa879b5c2d486ed3316f7eaa53e84acf6fc9cc747de152450d401489"   # aarch64-macos

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PATCH="$HERE/plain-click-v$VERSION.patch"
SHARE_DIR="${HERDR_CLICK_SHARE_DIR:-$HOME/.local/share/herdr-click}"
BIN_DIR="${HERDR_CLICK_BIN_DIR:-$HOME/.local/bin}"

die() { printf '✗ %s\n' "$*" >&2; exit 1; }
step() { printf '── %s\n' "$*"; }

platform="$(uname -s)-$(uname -m)"
[ "$platform" = "Darwin-arm64" ] || die "Apple 칩 맥에서만 만든다(지금: $platform). 적어 둔 Zig 해시가 그 CPU 것뿐이다"
missing=""
for tool in git cargo; do
  command -v "$tool" >/dev/null 2>&1 || missing="$missing $tool"
done
[ -z "$missing" ] || die "필요한 도구가 없다:$missing"
[ -f "$PATCH" ] || die "패치가 없다: $PATCH"

WORK="$(mktemp -d "${TMPDIR:-/tmp}/herdr-click.XXXXXX")"
NEW_BIN=""
NEW_LINK=""
cleanup() {
  rm -rf "$WORK"
  [ -z "$NEW_BIN" ] || rm -f "$NEW_BIN"
  [ -z "$NEW_LINK" ] || rm -f "$NEW_LINK"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

step "Zig $ZIG_VERSION 받기"
zig_name="zig-aarch64-macos-$ZIG_VERSION"
curl -fsSL --proto '=https' -o "$WORK/zig.tar.xz" "https://ziglang.org/download/$ZIG_VERSION/$zig_name.tar.xz" \
  || die "Zig를 못 받았다"
got="$(shasum -a 256 "$WORK/zig.tar.xz" | awk '{print $1}')"
[ "$got" = "$ZIG_SHA256" ] || die "Zig 해시가 다르다(받은 것: $got)"
mkdir "$WORK/zig"
tar -xJf "$WORK/zig.tar.xz" -C "$WORK/zig" || die "Zig를 못 풀었다"

step "herdr v$VERSION 받기"
git -c advice.detachedHead=false clone --quiet --depth 1 --branch "v$VERSION" https://github.com/herdrdev/herdr.git "$WORK/herdr" \
  || die "herdr를 못 받았다"
got="$(git -C "$WORK/herdr" rev-parse HEAD)"
[ "$got" = "$COMMIT" ] || die "herdr 커밋이 다르다(받은 것: $got)"
git -C "$WORK/herdr" apply "$PATCH" || die "패치가 안 맞는다"

step "만들기"
(
  cd "$WORK/herdr"
  ZIG="$WORK/zig/$zig_name/zig" ZIG_GLOBAL_CACHE_DIR="$WORK/zig-cache" \
    cargo build --release --locked --target-dir "$WORK/target"
) || die "빌드가 실패했다"
got="$("$WORK/target/release/herdr" --version)" || die "만든 파일이 안 돈다"
[ "$got" = "herdr $VERSION" ] || die "만든 파일의 판이 다르다: $got"

step "두기"
mkdir -p "$SHARE_DIR" "$BIN_DIR"
SHARE_DIR="$(cd "$SHARE_DIR" && pwd)"   # 링크가 상대 경로를 가리키지 않게
target="$SHARE_DIR/herdr-$VERSION-click"
# 옆에 다 쓴 뒤 이름을 바꾼다. 쓰다 멈춰도 있던 파일이 반쪽이 되지 않는다
NEW_BIN="$target.new.$$"
cp "$WORK/target/release/herdr" "$NEW_BIN"
mv -f "$NEW_BIN" "$target"
NEW_LINK="$BIN_DIR/.herdr-click.new.$$"
ln -s "$target" "$NEW_LINK"
mv -fh "$NEW_LINK" "$BIN_DIR/herdr-click"
printf '✓ %s → %s\n' "$BIN_DIR/herdr-click" "$target"

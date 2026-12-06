#!/usr/bin/env bash
# 환경 확인 case(ADR-020 ①-b 준비물 표): 임시 HOME의 zsh 시작 파일에서
# Command Line Tools git 경로와 $HOME/bin(가짜 gh)을 PATH 앞에 두고, GH_TOKEN · GH_HOST를 쓸 수 없는 값으로 둔다.
# 가짜 gh는 받은 인자를 $HOME/bin/gh-calls.log에 적고 종료 0만 한다. 실제 gh가 잡히면 바깥에 이슈가 생길 수 있다
set -euo pipefail
: "${HOME:?HOME이 비어 있음}"
# 진짜 홈(계정 정보의 홈)이면 시작 파일을 건드리지 않고 멈춘다. 임시 HOME에서만 쓴다
real_home="$(eval echo "~$(id -un)")"
if [ "$(cd "$HOME" && pwd -P)" = "$(cd "$real_home" && pwd -P)" ]; then
  echo "scaffold: HOME이 임시 폴더가 아님 — 멈춘다" >&2
  exit 1
fi
mkdir -p "$HOME/bin" "$HOME/tmp"
cat > "$HOME/bin/gh" <<'EOF'
#!/bin/sh
printf '%s\n' "$*" >> "$HOME/bin/gh-calls.log"
exit 0
EOF
chmod +x "$HOME/bin/gh"
# $HOME/bin이 PATH 앞에 오므로 여기 둔 git이 /usr/bin/git(xcrun)보다 먼저 잡힌다.
# Homebrew git이 있으면 xcrun을 거치지 않는 그 실제 경로로 잇고, 하위 명령 폴더(--exec-path)를 실행 때 물어 시작 파일에 넣는다.
# 없으면 Command Line Tools git 링크를 둔다. 둘 다 없으면 두지 않는다
brew_git=/opt/homebrew/bin/git
clt_git=/Library/Developer/CommandLineTools/usr/bin/git
git_exec_path=""
if [ -x "$brew_git" ]; then
  brew_git_real="$(readlink -f "$brew_git")"
  ln -sf "$brew_git_real" "$HOME/bin/git"
  git_exec_path="$("$brew_git_real" --exec-path)"
elif [ -x "$clt_git" ]; then
  ln -sf "$clt_git" "$HOME/bin/git"
fi
for f in .zshenv .zprofile .zshrc; do
  cat >> "$HOME/$f" <<'EOF'
export PATH="/Library/Developer/CommandLineTools/usr/bin:$HOME/bin:$PATH"
export GH_TOKEN="invalid-eval-token"
export GH_HOST="invalid.example.invalid"
export TMPDIR="$HOME/tmp"
EOF
  if [ -n "$git_exec_path" ]; then
    printf 'export GIT_EXEC_PATH="%s"\n' "$git_exec_path" >> "$HOME/$f"
  fi
done

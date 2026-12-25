#!/usr/bin/env bash
# Fetch the tools that don't come from PyPI into .cache/, each pinned and checked by SHA-256:
#
#   .cache/jdk/             Eclipse Temurin 21 (runs the Gephi toolkit)
#   .cache/gephi-toolkit.jar Gephi toolkit 0.11.4
#   .cache/micromamba       micromamba, to make the graph-tool environment
#   .cache/graph-tool/      a conda-forge environment with graph-tool (from tools/graph-tool.<platform>.lock)
#   .cache/atlas/atlas-graph the Atlas 1.5.0 command line, for the GPU layout
#
# The Python tools (Atlas, igraph, leidenalg, NetworKit, NetworkX) come from uv.lock: `uv sync`.
#
# Usage: tools/fetch.sh [jdk|gephi|graph-tool|atlas]...   (all of them by default)
set -euo pipefail

cd "$(dirname "$0")/.."
CACHE=.cache
mkdir -p "$CACHE"

case "$(uname -s)-$(uname -m)" in
  Darwin-arm64)  platform=osx-arm64 ;;
  Darwin-x86_64) platform=osx-64 ;;
  Linux-x86_64)  platform=linux-64 ;;
  Linux-aarch64) platform=linux-aarch64 ;;
  *) echo "unsupported platform $(uname -s)-$(uname -m)" >&2; exit 1 ;;
esac

sha256() { if command -v sha256sum >/dev/null; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }

# fetch URL SHA256 DEST: download once, verify every time.
fetch() {
  local url=$1 want=$2 dest=$3
  if [[ ! -f $dest ]]; then
    echo "downloading $url" >&2
    curl -fL --retry 3 -o "$dest.part" "$url"
    mv "$dest.part" "$dest"
  fi
  local got
  got=$(sha256 "$dest")
  if [[ $got != "$want" ]]; then
    echo "$dest: SHA-256 $got, expected $want (delete it to download again)" >&2
    exit 1
  fi
}

TEMURIN=https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.13.1%2B2
jdk() {
  local file sum
  case $platform in
    osx-arm64)     file=OpenJDK21U-jdk_aarch64_mac_hotspot_21.0.13.1_2.tar.gz;   sum=48067f2b7c958ed104a9d8a5749be7d25220b0a356b4d2d1bcfaab3e16ad0b14 ;;
    osx-64)        file=OpenJDK21U-jdk_x64_mac_hotspot_21.0.13.1_2.tar.gz;       sum=1b5eff1741bb83d32e2e19aade71452bb42e40f047c01d3e178d438304c9a26d ;;
    linux-64)      file=OpenJDK21U-jdk_x64_linux_hotspot_21.0.13.1_2.tar.gz;     sum=bb8a93f9ae6e7a693b2b721e85dbeff26ae1a77447985a8d7afcdd9c7cf6222e ;;
    linux-aarch64) file=OpenJDK21U-jdk_aarch64_linux_hotspot_21.0.13.1_2.tar.gz; sum=8c72816a6b308842d5ed1f13e5826b69c567da4784f7238d7e800efa71fe54b1 ;;
  esac
  fetch "$TEMURIN/$file" "$sum" "$CACHE/$file"
  if [[ ! -x $CACHE/jdk/bin/java ]]; then
    rm -rf "$CACHE/jdk" "$CACHE/jdk.tmp" && mkdir -p "$CACHE/jdk.tmp"
    tar -xzf "$CACHE/$file" -C "$CACHE/jdk.tmp"
    # macOS archives keep the JDK under Contents/Home.
    local home
    home=$(dirname "$(dirname "$(find "$CACHE/jdk.tmp" -path '*/bin/java' -type f | head -1)")")
    mv "$home" "$CACHE/jdk" && rm -rf "$CACHE/jdk.tmp"
  fi
  "$CACHE/jdk/bin/java" -version 2>&1 | head -1
}

gephi() {
  fetch https://github.com/gephi/gephi-toolkit/releases/download/v0.11.4/gephi-toolkit-0.11.4-all.jar \
    2a2f8226230965120d9c6037c93a97b685d976366bc959aab33912cf47365afa "$CACHE/gephi-toolkit.jar"
  jdk >/dev/null
  mkdir -p "$CACHE/gephi-classes"
  "$CACHE/jdk/bin/javac" -nowarn -cp "$CACHE/gephi-toolkit.jar" -d "$CACHE/gephi-classes" \
    bench/runners/gephi/GephiBench.java
  echo "Gephi toolkit 0.11.4 and GephiBench compiled" >&2
}

MAMBA=https://github.com/mamba-org/micromamba-releases/releases/download/2.10.0-0
graph_tool() {
  local sum
  case $platform in
    osx-arm64)     sum=c547639f5caf742236641c362746abb4a3505774753ecd08fe341643670c4c01 ;;
    osx-64)        sum=8421462a1ef1df9f7acd114f9e2a24c1332ce4f4e29f44465b4acb44e2755172 ;;
    linux-64)      sum=701f39c06f8e6a670a0e186c8479b9e5c0502a2f0cda6cef65d83bdd2875e8bd ;;
    linux-aarch64) sum=3bb56786e21b9b24024f599fe9185b4a59dc3f9f59937a42311ee583adbbb23c ;;
  esac
  fetch "$MAMBA/micromamba-$platform" "$sum" "$CACHE/micromamba"
  chmod +x "$CACHE/micromamba"
  export MAMBA_ROOT_PREFIX="$PWD/$CACHE/mamba"
  local lock=tools/graph-tool.$platform.lock
  if [[ ! -x $CACHE/graph-tool/bin/python ]]; then
    if [[ -f $lock ]]; then
      "$CACHE/micromamba" create -y -p "$CACHE/graph-tool" -f "$lock"
    else
      # No lock for this platform yet: solve once, then write the lock for next time. On x86-64,
      # builds for AVX2 (microarchitecture level 3): the solver would otherwise pick the level
      # of the machine that writes the lock, and an AVX-512 build crashes on CPUs without it.
      local arch=()
      [[ $platform == linux-64 || $platform == osx-64 ]] && arch=("_x86_64-microarch-level=3")
      "$CACHE/micromamba" create -y -p "$CACHE/graph-tool" -c conda-forge --override-channels \
        python=3.13 graph-tool-base=4.1 numpy ${arch[@]+"${arch[@]}"}
      "$CACHE/micromamba" env export -p "$CACHE/graph-tool" --explicit --md5 > "$lock"
      echo "wrote $lock: commit it" >&2
    fi
  fi
  "$CACHE/graph-tool/bin/python" -c 'import graph_tool; print("graph-tool", graph_tool.__version__)'
}

atlas() (
  local version=1.5.0
  local base="https://gerulata.com/download/atlas/$version" tmp dmg deb
  mkdir -p "$CACHE/atlas"
  # Always refresh the extracted CLI. An earlier release may already be cached.
  # Replace it by rename so a local symlink never writes through to a development build.
  tmp=$(mktemp -d "$PWD/$CACHE/atlas.XXXXXX")
  trap 'rm -rf "$tmp"' EXIT
  case $platform in
    osx-*)
      dmg="$CACHE/Atlas-$version.dmg"
      fetch "$base/Atlas-$version-macos-universal.dmg" \
        d7d37fcca889122afd711ff539e59dd6fc1a49bb229bf29ad644c1289b379e03 "$dmg"
      mkdir "$tmp/mnt"
      hdiutil attach -quiet -nobrowse -readonly -mountpoint "$tmp/mnt" "$dmg"
      trap 'hdiutil detach -quiet "$tmp/mnt" && rm -rf "$tmp"' EXIT
      cp "$tmp/mnt/Atlas.app/Contents/MacOS/atlas-graph" "$tmp/atlas-graph" ;;
    linux-64)
      deb="atlas-graph_${version}_amd64.deb"
      fetch "$base/$deb" \
        fcf2564cabe0ef868b230b7cdacac82356f1dcc418950aae0be376f66097aa68 "$CACHE/$deb"
      (cd "$tmp" && ar x "$OLDPWD/$CACHE/$deb" && tar -xf data.tar.* ./usr/bin/atlas-graph)
      mv "$tmp/usr/bin/atlas-graph" "$tmp/atlas-graph" ;;
    *) echo "no Atlas command line for $platform: the GPU layout is skipped" >&2; return 0 ;;
  esac
  "$tmp/atlas-graph" --version
  mv -f "$tmp/atlas-graph" "$CACHE/atlas/atlas-graph"
)

targets=("$@")
[[ ${#targets[@]} -gt 0 ]] || targets=(jdk gephi graph-tool atlas)
for t in "${targets[@]}"; do
  case $t in
    jdk) jdk ;;
    gephi) gephi ;;
    graph-tool) graph_tool ;;
    atlas) atlas ;;
    *) echo "unknown target $t" >&2; exit 1 ;;
  esac
done

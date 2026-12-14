#!/bin/sh
# build.sh - build the typst.ts web compiler 0.7.0 (Typst 0.14.2) with PDF/UA-1 export.
#
# The npm build of @myriaddreamin/typst-ts-web-compiler 0.7.0 exports PDF without any standard
# (get_artifact calls ExportPdfTask::default()). The Atelier must give the same PDF as the
# repository, PDF/UA-1 included, so it ships this build: the upstream tag, plus a 5-line patch
# (0.7.0-pdfua.patch) that adds format 3 = PDF with the standard "ua-1".
#
# Usage: sh tools/typst-ts/build.sh [OUT_DIR]      (default: dist/typst-ts)
# Needs: git, rustup (the toolchain 1.89 of the tag is installed), curl, network for crates.io and
# GitHub (binaryen's wasm-opt, version_117 as wasm-pack 0.13.1 uses, checked by sha256).
# CARGO_TARGET_DIR, when set, keeps the compiled crates between two runs.
# Output: typst_ts_web_compiler.mjs, typst_ts_web_compiler_bg.wasm, SHA256SUMS, BUILD.txt.
# About 6 minutes on 4 cores. The workflow .github/workflows/typst-ts.yml runs the same script.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${1:-dist/typst-ts}
TAG=v0.7.0
COMMIT=0501ced21131dccc68d12c5602cdb20909a52541
TOOLCHAIN=1.89
WASM_PACK=0.13.1
BINARYEN=version_117
BINARYEN_SHA256=3dc677006555b355ea2da5e82602065a161d5e83eaefd3f759afa00b96e83212
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

git clone --quiet --depth 1 --branch "$TAG" https://github.com/Myriad-Dreamin/typst.ts.git "$WORK/src"
got=$(git -C "$WORK/src" rev-parse HEAD)
if [ "$got" != "$COMMIT" ]; then
  echo "build.sh: tag $TAG points to $got, expected $COMMIT; refusing to build" >&2
  exit 1
fi
git -C "$WORK/src" apply "$HERE/0.7.0-pdfua.patch"

rustup toolchain install "$TOOLCHAIN" --profile minimal --component rust-src --target wasm32-unknown-unknown >/dev/null
if ! command -v wasm-pack >/dev/null 2>&1 || ! wasm-pack --version | grep -q " $WASM_PACK\$"; then
  cargo install wasm-pack --version "$WASM_PACK" --locked --root "$WORK/tools" >/dev/null
  PATH="$WORK/tools/bin:$PATH"
fi

# wasm-opt: downloaded and checked here rather than by wasm-pack, which fails behind some proxies.
tgz="binaryen-$BINARYEN-x86_64-linux.tar.gz"
curl -sSfL -o "$WORK/$tgz" "https://github.com/WebAssembly/binaryen/releases/download/$BINARYEN/$tgz"
echo "$BINARYEN_SHA256  $WORK/$tgz" | sha256sum -c - >/dev/null
tar -xzf "$WORK/$tgz" -C "$WORK"
WASM_OPT="$WORK/binaryen-$BINARYEN/bin/wasm-opt"

cd "$WORK/src/packages/compiler"
# The package's "build" script, without the JS debundling step; then wasm-opt with the flags of
# [package.metadata.wasm-pack.profile.release] in packages/compiler/Cargo.toml.
wasm-pack build --release --no-opt --target web --scope myriaddreamin -- --no-default-features --features web,misc
"$WASM_OPT" -O --enable-bulk-memory --enable-sign-ext --enable-nontrapping-float-to-int \
  pkg/typst_ts_web_compiler_bg.wasm -o pkg/typst_ts_web_compiler_bg.opt.wasm
mv pkg/typst_ts_web_compiler_bg.opt.wasm pkg/typst_ts_web_compiler_bg.wasm

cp pkg/typst_ts_web_compiler.js "$OUT/typst_ts_web_compiler.mjs"
cp pkg/typst_ts_web_compiler_bg.wasm "$OUT/typst_ts_web_compiler_bg.wasm"
cd "$OUT"
sha256sum typst_ts_web_compiler.mjs typst_ts_web_compiler_bg.wasm > SHA256SUMS
{
  echo "typst.ts $TAG ($COMMIT) + tools/typst-ts/0.7.0-pdfua.patch"
  echo "rustc: $(rustup run "$TOOLCHAIN" rustc --version)"
  echo "wasm-pack: $(wasm-pack --version)"
  echo "wasm-opt: $("$WASM_OPT" --version)"
} > BUILD.txt
cat SHA256SUMS

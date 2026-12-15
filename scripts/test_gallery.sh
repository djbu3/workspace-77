#!/bin/bash
set -eu
mkdir -p work/browser-tmp work/qa
node -e "const fs=require('fs'),z=require('zlib');fs.writeFileSync('work/qa/deps.tar',z.brotliDecompressSync(fs.readFileSync('work/qa/node_modules/@sparticuz/chromium/bin/al2023.tar.br')))"
tar -xf work/qa/deps.tar -C work/qa
LD_LIBRARY_PATH="$PWD/work/qa/lib" TMPDIR="$PWD/work/browser-tmp" node scripts/browser.mjs

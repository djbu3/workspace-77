#!/bin/bash
set -eu
mkdir -p work/font
curl --retry 2 -fsSL 'https://raw.githubusercontent.com/google/fonts/333480ba7b601a89b75e5e84352c6cdf48086593/ofl/robotomono/RobotoMono%5Bwght%5D.ttf' -o work/font/RobotoMono.ttf
test "$(git hash-object work/font/RobotoMono.ttf)" = "f21d1d716bce3cc756bc618d32be71ce6f733f81"

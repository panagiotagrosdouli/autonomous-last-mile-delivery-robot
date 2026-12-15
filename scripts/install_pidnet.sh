#!/usr/bin/env bash
# The official PIDNet implementation is MIT licensed; keep its LICENSE and cite the authors.
set -euo pipefail
target="${1:-third_party/PIDNet}"
revision=4c158cf24ce432f0a8cb43364fae38d93cee0dc3
if [ ! -d "$target/.git" ]; then mkdir -p "$(dirname "$target")"; git clone --no-checkout https://github.com/XuJiacong/PIDNet.git "$target"; fi
git -C "$target" checkout --detach "$revision"
test "$(git -C "$target" rev-parse HEAD)" = "$revision"

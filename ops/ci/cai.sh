#!/usr/bin/env bash
# stdout chỉ chứa đường dẫn công cụ đã kiểm phiên bản.
set -euo pipefail
umask 077
home=$(realpath -m "${PA_CI_HOME:-$HOME/.local/share/phoneagent-ci}")
sha=087c9b2fba261e3fb9ec5611ec436119a14daeea # v2.3.3
bin="$home/bin/lefthook-$sha"
if [[ ${1:-} == --path ]]; then
    printf '%s\n' "$bin"
    exit 0
fi
mkdir -p "$home/bin"
exec 9>"$home/install.lock"
flock 9
if [[ ! -x "$bin" ]]; then
    tmp=$(mktemp -d "$home/build.XXXXXXXX")
    trap 'rm -rf -- "$tmp"' EXIT
    git init --quiet --bare "$tmp/git"
    git -C "$tmp/git" fetch --quiet --depth=1 https://github.com/evilmartians/lefthook.git "$sha"
    mkdir "$tmp/src"
    git -C "$tmp/git" archive "$sha" | tar -x -C "$tmp/src"
    cd "$tmp/src"
    export GOMODCACHE="$home/mod" GOCACHE="$home/cache" GOTOOLCHAIN=local
    nice -n 10 ionice -c 3 go build -mod=readonly -trimpath -buildvcs=false \
        -tags no_self_update -ldflags "-s -w -X github.com/evilmartians/lefthook/v2/internal/version.commit=$sha" \
        -o "$tmp/lefthook" .
    cp LICENSE "$home/bin/LICENSE-$sha"
    mv "$tmp/lefthook" "$bin"
fi
if [[ $("$bin" version --verbose) != "2.3.3 $sha" ]]; then
    echo "Sai bản Lefthook tại $bin" >&2
    exit 1
fi
printf '%s\n' "$bin"

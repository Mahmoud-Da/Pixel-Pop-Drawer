#!/usr/bin/env bash
set -euo pipefail

action="${1:-enable}"
platform="$(uname -s)"

if [[ "${platform}" == "Darwin" ]]; then
    if [[ ! -x /opt/X11/bin/xhost ]]; then
        echo "XQuartz is required. Install it from https://www.xquartz.org/." >&2
        exit 1
    fi

    if [[ "${action}" == "disable" ]]; then
        auth_file="$(
            ps -ax -o command= |
                awk '$1 == "/opt/X11/bin/Xquartz" && $2 == ":0" {
                    for (i = 1; i <= NF; i++) {
                        if ($i == "-auth") { print $(i + 1); exit }
                    }
                }'
        )"
        if [[ -n "${auth_file}" ]]; then
            DISPLAY=:0 XAUTHORITY="${auth_file}" /opt/X11/bin/xhost -localhost
        fi
        exit 0
    fi

    # XQuartz only reads this preference when its X server starts.
    defaults write org.xquartz.X11 nolisten_tcp -bool false

    if ! lsof -nP -iTCP:6000 -sTCP:LISTEN >/dev/null 2>&1; then
        open -na XQuartz
        for _attempt in {1..20}; do
            if lsof -nP -iTCP:6000 -sTCP:LISTEN >/dev/null 2>&1; then
                break
            fi
            sleep 1
        done
    fi

    if ! lsof -nP -iTCP:6000 -sTCP:LISTEN >/dev/null 2>&1; then
        echo "XQuartz did not open TCP display :0. Quit XQuartz and retry." >&2
        exit 1
    fi

    auth_file="$(
        ps -ax -o command= |
            awk '$1 == "/opt/X11/bin/Xquartz" && $2 == ":0" {
                for (i = 1; i <= NF; i++) {
                    if ($i == "-auth") { print $(i + 1); exit }
                }
            }'
    )"
    if [[ -z "${auth_file}" ]]; then
        echo "Could not locate the active XQuartz authorization file." >&2
        exit 1
    fi

    DISPLAY=:0 XAUTHORITY="${auth_file}" /opt/X11/bin/xhost +localhost
    echo "XQuartz is ready for Docker on host.docker.internal:0."
elif command -v xhost >/dev/null 2>&1; then
    if [[ "${action}" == "disable" ]]; then
        xhost -local:docker
    else
        xhost +local:docker
    fi
else
    echo "xhost is required to forward this desktop application to Docker." >&2
    exit 1
fi

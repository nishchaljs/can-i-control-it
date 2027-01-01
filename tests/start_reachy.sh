#!/bin/bash
# Starts the robot software in simulation with a clean home folder and no internet, so nothing is sent out.
cd "$(dirname "$0")"; rm -rf home/r; mkdir -p home/r
HOME=$PWD/home/r XDG_CONFIG_HOME=$PWD/home/r/.config HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 NO_PROXY=localhost,127.0.0.1 \
  exec "${REACHY_DAEMON:-reachy-mini-daemon}" --mockup-sim --headless "$@"

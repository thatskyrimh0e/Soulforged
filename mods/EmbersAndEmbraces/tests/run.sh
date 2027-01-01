#!/bin/sh
# Engine-independent tests; needs only a C++20 compiler.
set -e
cd "$(dirname "$0")"; out="$(mktemp -d)"; trap 'rm -rf "$out"' EXIT
"${CXX:-g++}" -std=c++20 -O1 -g -Wall -Wextra -fsanitize=address,undefined -I../src -isystem ../extern test_core.cpp ../src/Pose.cpp ../src/Figure.cpp -o "$out/t"
"$out/t" ..

#!/bin/sh
# Engine-independent tests; needs a C++23 compiler and Python 3.
set -e
cd "$(dirname "$0")"; out="$(mktemp -d)"; trap 'rm -rf "$out"' EXIT
"${CXX:-g++}" -std=c++23 -O1 -g -Wall -Wextra -Wno-missing-field-initializers -fsanitize=address,undefined -I../src -isystem ../../EmbersAndEmbraces/extern test_household.cpp ../src/Household.cpp -o "$out/t"
"$out/t"
python3 test_plugin.py

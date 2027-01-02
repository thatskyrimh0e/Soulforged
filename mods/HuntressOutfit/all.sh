# build everything, test it, then pose it (independent parts side by side)
P=../cabin/v/bin/python; ($P gtex.py >/dev/null & $P build.py | tail -6 && $P esp.py; wait); $P chk.py | tail -4; for q in stand walk sit; do $P pose.py $q $q.pkl & done; wait

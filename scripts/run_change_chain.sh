#!/bin/bash
# D96: real-data replays from the code change, SARSOP on the 9-symbol set, into results/iter5r_s9_change.
# Resumable like run_s9_chain.sh: a step logged 'end <name> exit 0' in chain_status.txt is skipped.
cd /home/user/CanaryRolloutsUnderNNoisyTelemetry
export CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions CANARY_SYMBOLS=9 CANARY_REPLAY_FROM_CHANGE=1
OUT=results/iter5r_s9_change
touch $OUT/chain_status.txt
run() { name=$1; shift; grep -q "end $name exit 0" $OUT/chain_status.txt && return; echo "$(date +%H:%M) start $name" >> $OUT/chain_status.txt
  "$@" > $OUT/${name}_log.txt 2>&1; echo "$(date +%H:%M) end $name exit $?" >> $OUT/chain_status.txt; }
run t6_perfherder uv run python scripts/perfherder_test.py
run t6_latency_only uv run python scripts/latency_only.py
PERFHERDER_SET=t6b run t6b_perfherder uv run python scripts/perfherder_t6b.py
run t7_nightly uv run python scripts/nightly_crash_test.py
run t8_rust uv run python scripts/series_tests.py t8
run pooled uv run python scripts/pooled_real.py
run t6h_replay uv run python scripts/heldout_mozilla.py replay
echo "$(date +%H:%M) ALLDONE" >> $OUT/chain_status.txt

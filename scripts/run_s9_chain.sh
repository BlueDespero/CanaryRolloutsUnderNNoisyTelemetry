#!/bin/bash
# D90: real-data replays with SARSOP on the 9-symbol set, into results/iter5r_s9.
# Resumable: a step whose log in chain_status.txt says 'end <name> exit 0' is skipped,
# because the container is recycled between sessions and kills background jobs.
cd /home/user/CanaryRolloutsUnderNNoisyTelemetry
export CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions CANARY_SYMBOLS=9
OUT=results/iter5r_s9
run() { name=$1; shift; grep -q "end $name exit 0" $OUT/chain_status.txt && return; echo "$(date +%H:%M) start $name" >> $OUT/chain_status.txt
  "$@" > $OUT/${name}_log.txt 2>&1; echo "$(date +%H:%M) end $name exit $?" >> $OUT/chain_status.txt; }
run d68_solve uv run python scripts/fair_tests.py solve
run d68_ibm uv run python scripts/fair_tests.py ibm
run d68_wiki uv run python scripts/fair_tests.py wiki
run d68_summary uv run python scripts/fair_tests.py summary
run e1_solve uv run python scripts/onset_model.py solve
run e1_ibm uv run python scripts/onset_model.py ibm
run e1_summary uv run python scripts/onset_model.py summary
run t6_perfherder uv run python scripts/perfherder_test.py
PERFHERDER_SET=t6b run t6b_perfherder uv run python scripts/perfherder_t6b.py
run t7_nightly uv run python scripts/nightly_crash_test.py
run t8_rust uv run python scripts/series_tests.py t8
run d74_solve uv run python scripts/onset_real.py solve
run d74_replay uv run python scripts/onset_real.py replay
run d74_pooled uv run python scripts/pooled_real.py
run d75_t6h_convert uv run python scripts/heldout_mozilla.py convert
run d75_t6h_replay uv run python scripts/heldout_mozilla.py replay
run t3_firefox uv run python scripts/firefox_replay.py
echo "$(date +%H:%M) ALLDONE" >> $OUT/chain_status.txt

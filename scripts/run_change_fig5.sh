#!/bin/bash
# D96: inputs of the held-out figure (Fig. heldout_shift) from the code change, fixed-health SARSOP on the
# 9-symbol set, into results/iter5r_s9_change. Run after run_change_chain.sh (it needs that chain's runs and
# the latency-only SARSOP solves). Resumable, as run_change_chain.sh.
cd /home/user/CanaryRolloutsUnderNNoisyTelemetry
export CANARY_CALIBRATION=iter5r CANARY_SOLUTION_CACHE=.cache/solutions CANARY_SYMBOLS=9 CANARY_REPLAY_FROM_CHANGE=1
export OMP_NUM_THREADS=1
OUT=results/iter5r_s9_change
run() { name=$1; shift; grep -q "end $name exit 0" $OUT/chain_status.txt && return; echo "$(date +%H:%M) start $name" >> $OUT/chain_status.txt
  "$@" > $OUT/${name}_log.txt 2>&1; echo "$(date +%H:%M) end $name exit $?" >> $OUT/chain_status.txt; }
run evidence_audit uv run python scripts/evidence_audit.py
run curves_grids uv run python scripts/onset_real.py curves
run d76_traces uv run python scripts/d76_real.py traces
run heldout_budget uv run python scripts/heldout_budget.py
run fig_heldout_shift uv run python scripts/make_figures.py --only heldout_shift
echo "$(date +%H:%M) FIG5DONE" >> $OUT/chain_status.txt

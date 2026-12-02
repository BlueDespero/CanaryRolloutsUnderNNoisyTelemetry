# Win the canary paper on clarity, not compute

The most valuable thing to do in the 16 days before Fri 4 Dec is to explain the results the project already has, not to add new ones. The AA228/CS238 rubric gives **60 of its 100 quality points to clarity and communication** and has no criterion for novelty or difficulty. On evaluation the project already goes past the strongest public past papers: tuned industry baselines, common random numbers, 28 wrong-model worlds, a pre-registered refit and four real-data tests. Its gaps are elsewhere. There is **no draft, no bibliography and no model diagram**. The strongest "why a POMDP" evidence is buried in older findings. And the headline margin (**+1.43 ± 0.21 and +1.69 ± 0.20 outage-minutes per 100 releases** over the best tuned rule) reads as small unless it is decomposed. A POMDP (partially observable Markov decision process) is a planning model where the true state, here the release's health, is hidden and has to be inferred from noisy observations.

Three analyses can be built from results that are already committed, with no new simulation runs. Each takes hours:
- **an ablation ladder**, which removes the solver's parts one at a time to show what each adds: QMDP and FIB never ship; the belief-threshold rule; fixed versus tuned symbols;
- **a value-ceiling decomposition**, showing SARSOP captures about **95%** of the value any monitor could get, against about **80%** for the best tuned rule;
- **a statistics package**: multiple-comparison control, equivalence tests for "ties", and block-bootstrap intervals on the real data.

Only one new experiment justifies reopening a recorded decision: a mid-rollout onset hazard (reopens D16), or its cheaper diagnostic cousin, a CUSUM baseline. The onset hazard should improve the IBM incident result, not reverse it. Everything else is best framed honestly as a limitation or future work: the latency offset, the online solver, robust POMDPs.

## Sixty rubric points reward communication, and the evaluation already clears the bar

The final paper is graded on a **120-point rubric**:
- **20 points** for submitting;
- **ten criteria of 10 points each**. Six concern presentation: problem stated, approach stated, figures, structure, writing quality and abstract. Four concern substance: justification of the approach, quantitative analysis, discussion of limitations, and references.

The spec also requires enough detail that "someone with a reasonable background in the area could reproduce your results" ([AA228 Final Project page, via the 11 Nov verbatim copy](https://aa228.stanford.edu/final-project/)). The clause "includes discussion of limitations, assumptions, and future work" is new since the 2024 rubric ([Wayback, Aug 2024](https://web.archive.org/web/20240803075701/https://aa228.stanford.edu/final-project/)). That makes the project's honest negative real-data results gradable content, not an embarrassment. Peer reviewers answer Smith's referee questions:
- How sensitive are the results to the assumptions?
- Are confidence intervals given for a stochastic simulation?
- Is there an adequate discussion of *why* the results came out as they did?

([Smith 1989, §4](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf)). AA228 publishes no best-project award. The follow-on course AA229/CS239 does give a best-paper award, and it asks continuation projects to explain how they extend the earlier work ([AA229 page, search snippet](https://aa229.stanford.edu/?p=26)). A concrete future-work list therefore doubles as a plan for the next course. *Verify before relying on it:* the course hosts were blocked in this session. The rubric wording comes from the copy saved on 11 Nov plus 2026 search snippets, not a fresh read.

The 14 public 2018–2020 past papers the planning research read set a clear bar:
- the strongest solo paper solved a **9-state MDP with value iteration over 500 simulations** and broke out crash-versus-go-around safety outcomes ([final49](https://web.stanford.edu/class/aa228/reports/2020/final49.pdf));
- weak papers tied at the ceiling, used 10 seeds, tuned on the test set, or cited one reference ([final133](https://web.stanford.edu/class/aa228/reports/2019/final133.pdf), [final183](https://web.stanford.edu/class/aa228/reports/2018/final183.pdf), [final151](https://web.stanford.edu/class/aa228/reports/2019/final151.pdf));
- **none of the 14 used SARSOP** or any other point-based offline solver. SARSOP solves the POMDP offline by searching only the beliefs the policy can actually reach.

This project exceeds that bar on every evaluation axis: 1,500 evaluation releases per health state on a seed kept separate from tuning, oracle tuning, and pre-registered worlds. So the risk has flipped. The danger is no longer thin evidence. It is a six-page paper too dense to score well on the 60 clarity points ([grading audit](<../research_notes/Improving the canary POMDP paper/grading_and_gap_audit.md>)).

The concrete gaps are structural. **No `.bib` file exists.** The only LaTeX is the status-update skeleton. `figures/paper/` has **no schematic of the model**, although the rubric explicitly rewards diagrams for "complex concepts". The plan reserves only Mon 30 Nov – Fri 4 Dec for drafting. Three things squeeze the calendar:
- Project 3 (due Fri 20 Nov) must be hand-typed by the student, so Claude cannot help with it;
- Thanksgiving falls on Thu 26 Nov;
- the student writes all the prose (course rule D7).

The draft should therefore start this week, in parallel with Claude running the analyses below. The project's Formulation and Related-work sections can be written now, because nothing below changes them.

## Three analyses from committed results explain where the margin comes from

### QMDP and FIB never ship, which is the "why a POMDP" argument

The "Appropriateness of Approach" criterion asks why *this* method suits *this* problem, and the project holds unusually direct evidence. QMDP and FIB are two cheap approximate solvers:
- **QMDP** plans as if the hidden state will be revealed after one step;
- **FIB** (fast informed bound) refines QMDP by accounting for the next observation only.

In the iteration 5 main scenarios both earn a healthy-release return of **−0.1999**: **99.9% of healthy releases are cut off after about 1,995 holds and never ship**. SARSOP earns **+0.2396** ([costs_table.csv](../results/iter5/costs_table.csv), rows QMDP/FIB). The mechanism matches the course theme that "representation and approximation" decide success ([AA228 home](https://aa228.stanford.edu/)):
- silent bugs, bad releases with healthy-looking telemetry, mean a quiet window never fully clears a release;
- an approximation that undervalues information gathering therefore waits forever ([iter2 findings, finding 7](../results/iter2_findings.md)).

Neither row appears in the iteration 5 tables today.

The recommended fix (about 1–2 hours, no new runs) is a single ablation ladder in the main table, each step in outage-minutes per 100 releases and percentages:
1. QMDP/FIB (never ship);
2. the B7 belief threshold, a rule that rolls back once the Bayes estimate of "bad" passes a tuned level: belief tracking without lookahead;
3. SARSOP with the fixed 9 observation symbols;
4. SARSOP with the tuned 16 symbols;
5. SPRT as the reference. SPRT, the sequential probability ratio test, adds up evidence window by window until it crosses a limit, and is the best tuned industry-style rule.

The committed numbers already fill the ladder:
- B7 reaches SARSOP's Pareto curve only by **rolling back 7% of healthy releases** (SARSOP 0–0.1%);
- tuned symbols add **+0.44 ± 0.12 and +0.70 ± 0.14** outage-min/100 over fixed symbols;
- even fixed-symbol SARSOP beats SPRT ([iter5 findings §1, §9](../results/iter5_findings.md)).

This answers staff question 1 ("how do we show the POMDP is worth it against a tuned SPRT?") and Smith's "why" question in one table.

### A value ceiling shows how much of the attainable gain each policy captures

The most informative new number costs seconds of computing. It needs three values, each worked out exactly by dynamic programming on the stage chain:
- a **visible-information oracle**: a monitor told whether the release has a visible bug, which still cannot see silent ones;
- a **full-information** value, where silent bugs are revealed too;
- the **best "blind" plan**, which ignores telemetry and follows the best fixed schedule.

Scratch calculations for the method notes give these results at the drift-0.0373 main ([method extensions, Calculation 2](<../research_notes/Improving the canary POMDP paper/method_extensions.md>)):

| Step | Value (score/release) | Gap to the next step |
|---|---|---|
| Blind plan (ignores telemetry) | 0.17702 | SARSOP is **10.1 outage-min/100** better |
| SPRT, best tuned rule | 0.20646 | SARSOP is **1.43** better |
| SARSOP (lower bound, tuned symbols) | 0.21134 | the oracle is only **0.48** better |
| Visible-information oracle | 0.21295 | silent bugs cost the rest |
| Full information (unattainable) | 0.22807 | — |

Between the blind plan and the oracle, **SARSOP captures 95.5% of the attainable gain and SPRT 81.9%**. At drift 0.0746 the figures are **94.1% and 78.0%**, with **0.63** outage-min/100 left above SARSOP.

This reframes the headline. The problem is not "SARSOP wins by a small number". It is that SARSOP leaves almost nothing on the table, while the best rule leaves about four times as much. It also bounds what any better solver or continuous observations could add in simulation: **at most 0.48–0.63 outage-min/100**. That answers staff question 5 without building an online solver.

A companion calculation measures how much per-window evidence each symbol set keeps. It uses the Kullback–Leibler (KL) divergence, the expected evidence one window gives for "mild bug" over "healthy". The **tuned 16 symbols keep 76–82%** of the evidence in the raw telemetry and the **fixed 9 keep 36–60%**, so tuning the alphabet is where the information is recovered.

Effort is **4–6 hours** including a waterfall figure, plus about 1 hour to repeat it across the 24 sweep points and 18 prices. Three cautions apply:
- The scratch scripts live in a temporary directory and must be rewritten as a committed script before any number is cited.
- "Blind" must be defined as the best open-loop plan with the stage observed, not the textbook's single-action blind bound.
- A **0.0004 discrepancy** between the computed full-information value (0.22807) and the repository's QMDP value (0.22769) is unresolved. That is about 0.1 outage-min/100, and it must be explained before the full-information step is printed.

### A statistics package turns "tie" into a defensible claim

The simulated comparisons are already rigorous: paired 95% intervals under common random numbers (every policy sees identical simulated telemetry), a separate tuning seed, and pre-registered worlds. **The main margins sit about 13 standard errors from zero**, so no correction can touch the headline. Four soft spots remain, each costing hours ([method extensions, statistical rigor](<../research_notes/Improving the canary POMDP paper/method_extensions.md>)):

1. **Multiple comparisons.** About 68 margins are reported (sweeps, worlds, prices). The family should be stated and the count of wins re-checked under a Holm–Bonferroni correction, which tightens each test so the chance of any false "win" across all of them stays at 5%.
2. **"Ties".** "Tie" currently means only that the interval contains zero, which can just mean too few releases.
   - **TOST** (two one-sided tests; [Schuirmann 1987, via Cornell CSCU notes](https://cscu.cornell.edu/wp-content/uploads/equiv.pdf)) checks whether a difference lies within a pre-stated negligible margin. A natural margin is ±0.5 outage-min/100, the oracle headroom.
   - TOST separates genuinely equal results from underpowered ones such as the wrong-healthy-baseline world, **+0.39 ± 0.96**.
3. **Real-data intervals.** These currently treat neighbouring windows as independent.
   - A **moving-block bootstrap** (resampling runs of about 12 consecutive windows) suits T1.
   - A **cluster bootstrap by incident** suits T2, whose 175 runs are 25 incidents × 7 data centres.
   - This matters because T1's week-D latency ratio of **3.02** sits right at the pre-registered [1/3, 3] pass line.
4. **Small proportions.** **Wilson intervals** are a confidence interval for a proportion that behaves well near 0%. They suit figures such as "1.7% of mild bugs shipped", which is about 25 of 1,500 releases.

A fifth item, repeating baseline and alphabet tuning on 2–3 more tuning seeds for the two mains, shows that the win does not hinge on one lucky tuning draw. It is a new run, about 1–2 hours of computing, and needs the user's agreement under D52/D54.

### Explain the policy map before a reader flags it as a bug

The iteration 5 policy maps show three oddities a grader will query:
- **"hold" at the healthy corner at the 50% stage**;
- a narrow progress band at 25%;
- in both mains, the "non-monotone" ray check fails: along one straight line of beliefs the action switches three times.

D21 established these as near-ties, with hold beating progress by at most **5.3 × 10⁻⁴** (0.4% of return; [decisions.md D21](../docs/decisions.md)). The 50% case still needs about an hour of checking with SARSOP's action values: either a near-tie or unreachable beliefs, possibly an artefact of drawing silent bugs at their prior share. The result goes into a masked region or a one-clause caption.

Krishnamurthy's structural results give the theory link. In a stopping-time POMDP the set of beliefs where stopping is optimal is convex, and under monotone-likelihood-ratio observations the policy is a threshold curve ([Krishnamurthy tutorial, arXiv:1512.03873](https://arxiv.org/pdf/1512.03873), search summary only). Testing convexity of the rollback region per stage on the existing grid takes about 2 hours. It links the policy picture to a recognised theory, and reports the D21 band as a measured exception.

An ablation table built from existing sweep points rounds out this section, with no compute (about 1–2 hours). Each row shows Δ margin in outage-min/100:
- no silent state (silent share 0);
- no in-flight cost;
- error wobble 0, where the margin falls to **+0.15 ± 0.15**: with clean error counts B7 does as well;
- fixed versus tuned symbols.

## Related work places the paper as a first application, not a new method

Targeted searches on 18 Nov found **no published POMDP formulation of the canary progress/hold/rollback decision** ([related-work notes §2](<../research_notes/Improving the canary POMDP paper/related_work_and_novelty.md>)). The defensible claim is therefore an application-and-evaluation contribution, hedged "to our knowledge" (staff question 17). The hedge matters because Google Scholar, ACM DL and IEEE Xplore were not searched directly.

The literature falls into four strands, and each covers a different piece of the problem:
- **Sequential tests** decide when to stop a test at a fixed exposure, with a frequentist false-alarm guarantee: Netflix's anytime-valid canary tests ([Lindon et al., KDD 2022](https://arxiv.org/abs/2205.14762)) and Optimizely's mSPRT ([Johari et al.](https://arxiv.org/abs/1512.04922)). mSPRT, the mixture SPRT, averages the SPRT over unknown effect sizes so it stays valid under continuous peeking.
- **Adaptive ramp schedules** choose how much exposure comes next under a risk budget. They include Uber's staged rollout ([Zhao et al. 2019](https://arxiv.org/abs/1905.10493)) and the closest peer-reviewed formal work, a Bayesian constrained batched bandit for phased release ([Li, Mao, Bojinov, NeurIPS 2023](https://neurips.cc/virtual/2023/poster/72749)).
- **Production safety systems** are threshold-and-attribution pipelines: Meta's Service Health Checker ([ISSRE 2026 industry track](https://arxiv.org/html/2608.20513v1)), Microsoft's Gandalf ([NSDI '20](https://www.usenix.org/conference/nsdi20/presentation/li)) and Aegis.
- **Change-point detection of performance regressions in CI**, for example MongoDB's E-Divisive ([Daly et al., ICPE 2020](https://research.spec.org/icpe_proceedings/2020/proceedings/p67.pdf)).

The one existing MDP formulation of staged rollout uses Q-learning with **no hidden health** ([Pritchard et al., arXiv:2204.02189](https://arxiv.org/abs/2204.02189), preprint).

The differences to state in the related-work section, given here as content for the student to phrase:
- **Versus Pritchard:** hidden health and an offline-planned policy, not a fully observed, learned one.
- **Versus Uber:** detection and ramping form one planning problem in which "progress" is valued partly for the stronger signal it buys.
- **Versus Li–Mao–Bojinov:** a few discrete failure modes, including silent, an explicit rollback action, and expected cost rather than a high-probability budget.
- **Versus Netflix and Optimizely:** no frequentist guarantee, so the false-rollback rate must be reported empirically. It is (0–0.1%).

Three borrowed framings make the model legible to a POMDP reader:
- **A stopping-time POMDP with a controlled sensor.** Rollback and ship are the stopping actions; progress buys both exposure (risk) and sample size (information). Classical quickest change detection is the special case where the hidden chain jumps once ([Krishnamurthy, ch. 13](https://www.cambridge.org/core/books/partially-observed-markov-decision-processes/stopping-time-pomdps-for-quickest-change-detection/C99AC68C27F1823806DC7C588824BE15)).
- **Inspection and maintenance POMDPs.** There, point-based solvers beat tuned heuristic policies at "substantially lower costs" ([Morato et al., arXiv:2009.04547](https://arxiv.org/abs/2009.04547v1)). This is the same claim structure as this paper's, and it pre-empts "is beating heuristics in simulation a known pattern?".
- **Bayesian dose-finding trials.** These expose more units to learn more, at more risk ([Müller et al. 2006](https://pubsonline.informs.org/doi/10.1287/deca.1060.0079)).

The best "why now" citation is the Meta 2026 paper. It is peer-reviewed, from the largest-scale deployer, and it names noise, alert fatigue and threshold tuning as open problems. **Its full text was not readable here, so no number from it may be cited until arxiv.org is reachable.**

A reviewer who knows this literature will ask about four things the project lacks:
1. **A change-detection baseline: CUSUM or Shiryaev–Roberts.** CUSUM is a running sum of evidence that resets to zero, so it forgets old calm data ([Veeravalli & Banerjee, arXiv:1210.5552](https://arxiv.org/abs/1210.5552)).
2. **An mSPRT variant.**
3. **Adaptive step sizes.** The paper must say explicitly that the POMDP adapts the dwell time per stage, not the step size.
4. **The error-guarantee vocabulary,** reported per true health: false-alarm rate, miss rate, detection delay and time to full rollout, matching Uber's table.

Items 2–4 can be handled in text. For item 2, inside the simulator a Wald SPRT with known alternatives is at least as strong as mSPRT, because the alternatives really are known there; it is weaker under misspecification. Item 1 is the one baseline worth a decision (next section).

## Only one new experiment earns a decision before the freeze

Every item in this section needs the user's agreement. D52 and D54 bar new experiments before the freeze unless agreed, and each needs a decision entry (D57 onward) plus, for model changes, a pre-registration committed before the run, as `docs/plans/iteration-5-preregistration.md` was.

### Option 1: an onset hazard, the only in-model fix for the IBM result (reopens D16)

D55 found the mechanism behind the weak pre-registered IBM result (T2):
- with health fixed for a whole rollout, a belief policy that sees many calm windows becomes nearly certain the release is healthy;
- so a failure that starts later takes about as many windows again to show;
- SPRT recovers faster because it restarts its sum at each stage ([decisions.md D55](../docs/decisions.md)).

Shiryaev's Bayesian change-point model fixes exactly this. It adds a per-window probability ρ (the "hazard") that a healthy release turns bad, so the change time is geometric. The optimal rule then thresholds the posterior probability that the change has happened ([Tartakovsky et al., arXiv:1310.3285](https://arxiv.org/pdf/1310.3285), search summary).

The implementation is small:
- **Model:** only the transition matrix changes, and the 21 states stay. With ρ = 0 the model is bit-identical to today's, so every existing test keeps passing.
- **Solver:** SARSOP re-solves in seconds.
- **Simulator:** this is where most of the work is, because `run_episode` currently refuses non-deterministic transitions. Each episode's onset time must be drawn from its own random stream so all policies still see identical worlds.

The expected effect has a firm upper limit. The hazard caps the evidence a calm stretch can bank at about −ln ρ (about **7 nats** at ρ = 10⁻³; a nat is the natural unit of log-evidence). So detection after onset needs roughly **3–5 extra windows (15–25 minutes)** rather than "as many as were calm". But the post-hoc IBM run that starts *at* the incident, where onset timing plays no role, already shows SARSOP detecting **12–20% against 56–75%** for the fail-count rule and Kayenta's default. The remaining gap is noise: IBM's healthy drift is **τ ≈ 0.34 against 0.037** in the model ([iter5 findings §5](../results/iter5_findings.md)). **Expect T2 to improve, not to turn into a win.**

The cost:
- **Effort:** about 1.5–2 days plus 3–4 hours of computing.
- **Risk:** medium.
- **ρ has no empirical anchor:** no source found gives a base rate of delayed-onset canary faults. It would be a swept assumption: 0, 10⁻⁴, 10⁻³, 10⁻².
- **Any T2 rerun is post hoc,** because the incidents have been seen. Only simulated onset worlds with ρ fixed in advance would be confirmatory.

What to report:
- the "insurance premium" in the static world: the loss from planning for onset that never happens, in outage-min/100;
- in onset worlds: the % of late bugs caught, minutes from onset to rollback, and the % of healthy releases wrongly rolled back.

**User decision required:** D16 ("no delayed-onset faults", re-confirmed by the user on 13 Nov) must be reopened. Its own revisit clause says "new data shows real delayed onset", and the IBM replay is arguably that evidence. Staff question 2 asks exactly this.

### Option 2: a CUSUM baseline, the cheaper diagnostic

CUSUM is "the SPRT that forgets": one line of state, reset at zero, with a rollback threshold tuned on the tuning seed like every other rule. It needs **no model change and leaves D16 intact**. It is not costed in the notes; this report's estimate is half a day plus about 20 minutes of tuning per main and a T2 rerun.

Its value is attribution. Suppose CUSUM matches or beats SARSOP on IBM but loses in the static-health simulator. That cleanly pins the real-data null on the static-health assumption rather than on the POMDP approach, and that is a paper-worthy sentence of discussion. It also fills the most visible baseline gap in related work. Its IBM numbers would be post hoc, because the method was added after T2 was seen. **User decision required** (D52/D54). If only one experiment is approved, this report recommends CUSUM over the hazard: less effort, no reopened decision, and it addresses the same question.

### What to frame, not fix

| Candidate | Why not now | Framing that costs nothing |
|---|---|---|
| Hidden canary-offset factor (56 states) to fix T1's latency failure | 1–1.5 days; weak identifiability, because an offset and a mild bug's latency are the same signal; post hoc for T1; deferred in D52 pending staff question 21 | Industry avoids the offset by design: compare the canary against a **fresh same-age baseline**, not long-running production, because "cache warmup time, heap size, load-balancing algorithms" skew it ([Google Cloud blog, Google and Waze](https://cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze)). The model assumes such a baseline; the D37 "canary 5.3% slower" world already measures the cost (tie at 0.0373, win at 0.0746) |
| Online solver (POMCP, DESPOT) on continuous telemetry | The value ceiling caps its gain at **0.48–0.63 outage-min/100**. POMCP's tree degenerates with continuous observations ([POMCPOW paper, arXiv:1709.06196](https://arxiv.org/abs/1709.06196v2), summary only). POMCPOW is Julia-only, ruled out by D1. Deferred in D54 | Report the ceiling and the KL table as the answer. If a row is wanted: SARSOP leaves plus an exact filter with one-step lookahead, 6–10 h, which may come out slightly worse |
| Exact per-stage grid value iteration (Freudenthal triangulation; Lovejoy 1991) | SARSOP's own gap is already <0.05%; D3 and staff question 12 dropped hand-written exact VI | Appendix line at most; 4–6 h if the user reopens D3 |
| Robust or distributionally robust POMDP (Osogami 2015; [Nakao et al.](https://arxiv.org/pdf/1906.05988)) | No Python solver; custom value iteration | 28 wrong-model worlds *are* the textbook's robustness analysis (AFDM §14.3) |
| Finer P(bad) curve (6 points) | 10 scenarios, 2–4 h compute; existing points already show the margin scaling with P(bad) | Point to the 1.67%, 5%, 10% and 15% results |
| Adversarial failure search (AFDM §14.5) | Out of scope | Name it as future work |

## Practitioners read units, a decision table and an honest real-data section

Practitioners complain less about missing bad releases than about operating canary analysis:
- **Configuration is "a long, iterative process"**, and adjusting metrics and weights is "the hardest part".
- **Low-traffic canaries carry little signal**: Google advises at least 50 time-series points per metric ([Google Cloud blog](https://cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze)).
- **False alarms "stop innocent rollouts"** and waste developer time ([Gandalf, NSDI '20](https://www.usenix.org/conference/nsdi20/presentation/li)).
- In the project's own data, **27–67% of 355 GitLab.com canary alerts were not caused by a change** ([iter5 findings §7](../results/iter5_findings.md)).

These complaints line up with SARSOP's simulated advantages. A healthy release ships in **26 minutes against 32–33 for SPRT**, **0–0.1% of healthy releases are wrongly rolled back against 0.2%**, and **2% of mild bugs ship against 6–11%**. The paper should lead with these four practitioner units and put the reward score second. Every time, it should say "in a simulator calibrated to production noise".

Scaling to a deploy volume makes tenths of an outage-minute concrete. This report's arithmetic, from the iter5 table, simulation only:
- **per 100 healthy releases**, 6–7 minutes saved each is **10–12 hours less rollout time**;
- **per 1,000 releases**, mild bugs are about 26 of them (5% bad × 70% visible × about 73% mild), so SARSOP ships **about 0.5** and SPRT **1.6–2.9**.

Avoid dollar figures: no source for the cost of an outage-minute was found.

### Five presentation fixes

1. **A system diagram, missing today.** Stages 1→5→10→25→50→100%, telemetry windows, symbols, a belief over {healthy, mild, critical, silent}, the three actions, the two absorbing ends, and where raw-threshold rules versus belief rules plug in.
2. **A practitioner scorecard, missing today.** Four small panels with 95% intervals: % healthy wrongly rolled back, % mild bugs shipped, minutes to ship, outage-min/100. Show SARSOP, SPRT, the best documented default and B7. This is the strongest figure 1.
3. **The Pareto plot as the main analytical figure.** Simplify it:
   - one drift in the body;
   - axes zoomed to about 20–60 minutes;
   - direct labels instead of the 8-entry legend;
   - a "better" arrow.

   Its message is that **no one of the 450 rule settings is both faster and less harmful**.
4. **One forest plot of all about 70 margins.** It replaces `sweep_margins`, `misspec_regret` and `cost_margins`, saves about half a page, and shows "never loses" at a glance.
5. **One row of policy maps.** The caption should teach how to read a simplex: each corner means certainty of that health. Pair it with a distilled per-stage table. The belief traces gain from overlaying SPRT's decision times, so the 26-versus-33-minute gap has a visible cause.

Captions should state the takeaway first, then how to read the figure ([Rougier et al., Ten Simple Rules for Better Figures](https://pmc.ncbi.nlm.nih.gov/articles/PMC4161295)).

The distilled per-stage table is the most actionable deliverable for a practitioner. It gives, for each stage, the belief thresholds (or better, counts of consecutive flagged windows) at which SARSOP switches between progress, hold and rollback. That maps directly onto Flagger's `threshold` or Argo's `failureLimit`. The table must itself be evaluated as a policy on the same seeds, to report how much of SARSOP's margin it keeps. That evaluation is a new run and **needs the user's OK**. VIPER is the precedent: it extracted a small, checkable decision tree from a complex policy while matching its performance ([Bastani et al., NeurIPS 2018](https://arxiv.org/abs/1805.08328v2)). ACAS X, the textbook's own example of an offline-solved lookup table in deployment, would be a stronger precedent, but it was not checked against `docs/dm.pdf` in this session.

### Real-data tests as assumption checks

The real-data section should be a table of assumption tested → result → meaning, not a second leaderboard:

| Test | Assumption tested | Result | Meaning |
|---|---|---|---|
| T1, Wikimedia held-out weeks | Healthy canary noise matches the fit | Error channel calibrated (ratio 0.9); latency not, because of a steady 6.0–7.7% offset | The model is only as good as its healthy baseline |
| T2, IBM incidents | Canary comparison detects incidents | Tie: 6.9–7.4% detected at equal false alarms | Fleet-wide incidents are invisible to any canary comparison, which is a limit of canarying itself; plus static health and 10× noise |
| T3, Firefox 151.0 | Counts separate a bad release | No policy separates it | Undecidable without exposure; one clause or cut |
| T4, GitLab | Simulated false-alarm share is realistic | 27–67% real against 0–21% simulated for tuned rules | Quantifies the realism gap |

Two further points belong in the paper:
- **The pre-registration** (commit 0ecb7f8, before the fit) is rare in course projects and is what makes the null results credible. Stating which results are post hoc (D37, D55, and any new extension) is part of that credibility.
- **The real-data tie belongs in the abstract,** not only in the limitations.

## The ranked plan, with effort, risk and who decides

| Priority | Item | Rubric line or reader benefit | Effort | Risk | Needs user decision? |
|---|---|---|---|---|---|
| P0 | Start the draft (Formulation, Related work) and the `.bib` now | Structure, Writing, References, Abstract (50 pts) | Student, ongoing | Calendar | No |
| P0 | Ablation ladder with QMDP/FIB, B7, fixed vs tuned symbols | Appropriateness of approach | 1–2 h | Low | No (existing data) |
| P0 | Value ceiling and "% of attainable gain", plus the KL table | Analysis; "why" (Smith) | 4–6 h (+1 h across sweeps) | Low; resolve the 0.0004 gap | Decision entry only |
| P0 | System diagram and scorecard figure | Figures criterion | 3–5 h (estimate) | Low | No |
| P0 | Explain the 50%-stage policy oddity | Figures; "conclusions follow" | ~1 h | Low | No |
| P0 | One headline (iteration 5) in practitioner units; P(bad) 15% as one robustness row | Problem and results clarity | Writing | Low | No |
| P1 | Statistics package: Holm, TOST, block and cluster bootstrap, Wilson | Analysis; Smith's CI question | 6–8 h | Low; some ties become "inconclusive", the T1 3.02 verdict may flip | Decision entry only |
| P1 | Pareto simplification, forest plot, one-row policy maps | Figures | 3–4 h (estimate) | Low | No |
| P1 | Ablation table from sweeps; convexity check against Krishnamurthy | Discussion; theory link | 3–4 h | Low | No |
| P1 | Tuning-seed spread (2–3 seeds, mains only) | Credibility | 1–2 h compute | Low | **Yes** (D52/D54) |
| P1 | Distilled per-stage decision table, evaluated | Practitioner value | Half a day (estimate) | Medium (may keep little margin) | **Yes** (new run) |
| P2 | CUSUM baseline (main + T2, post hoc on IBM) | Related-work expectation; attribution of the IBM null | Half a day + compute (estimate) | Low–medium | **Yes** (D52/D54) |
| P2 | Onset hazard ρ, pre-registered onset worlds, exploratory T2 | Limitations → partial fix | 1.5–2 days + 3–4 h | Medium | **Yes**: reopen **D16**, plus D52/D54 |
| Frame | Latency offset, online solver, grid VI, robust POMDP, adversarial search, "resilience" and resource utilisation from the proposal | Limitations and future work | Writing | — | Offset: staff Q21; grid VI: reopen D3 |
| Housekeeping | AI disclosure (end of paper), cite the SARSOP_jll v0.96.1 build, remove the "It's cool, I promise" running head, fix the stale 15% docstring in `make_figures.py`, check Ed for status-update feedback and the page-limit answer (staff Q6) | Submitted; References | ~30 min | — | No |

A workable calendar:

| Dates | Work |
|---|---|
| Wed 18 – Sun 22 Nov | Claude builds the P0 analyses and figures while the student finishes Project 3 and starts the `.bib` and Formulation. The student reviews every script, because AI code is allowed only if understood. |
| Mon 23 – Wed 25 Nov | The student decides on CUSUM and/or the hazard. If yes, pre-register, run, and **stop new experiments by Fri 27 Nov**. |
| Fri 27 – Sun 29 Nov | Freeze: `/code-review`, the `paper-freeze` tag, rerun the figures, `/export` the transcript. Full first draft. |
| 30 Nov – 2 Dec | Revise against the rubric. |
| 3 – 4 Dec | Polish. |

The freeze is postponed but no new date is recorded: D54 still says Mon 30 Nov. **Record the new freeze date as a decision now**, so the paper's numbers have a fixed snapshot.

### Numbers to verify before citing

The following were read only through secondary copies or search snippets, because the hosts were blocked:
- Google SRE's "roughly 70% of outages are due to changes" (secondary copies of sre.google);
- the Workbook's 37% binary-push / 31% config-push split (one secondary site);
- DORA's "elite ≤5% change failure rate" and Uptime's 45–50% configuration-cause figures (secondary summaries);
- the Spinnaker baseline best-practices page (snippet);
- every quantitative detail of Li–Mao–Bojinov, Meta SHC, FBDetect's "99.7% false positive rate", and POMCPOW (arXiv snippets);
- Krishnamurthy's structural results and Osogami 2015 (summaries or secondary);
- the ResearchGate RL-canary "28% faster" claim (unverified, and better not cited);
- the AA228 rubric itself and the AFDM chapter-14 section list (11 Nov copy and a search snippet).

The method-note calculations (value ceiling, KL table) are reproducible from the repository but currently exist only as temporary scratch scripts.

## Conclusion

The project's evidence is strong enough that its weakest point is now presentation. The value ceiling changes what the paper can claim: SARSOP leaves at most **0.5–0.6 outage-min per 100 releases** on the table in simulation, while the best tuned rule leaves roughly **four times** as much. So the small headline margin is near the most any monitor could add, not a sign of a marginal method. The same number closes the online-solver question without building one. The real-data results are the project's most course-relevant material, not its embarrassment. The rubric now grades "limitations, assumptions", and a pre-registered test that locates a specific broken assumption (a 6–8% same-age-baseline offset, onset after calm windows) is exactly that content.

The single strategic choice for the user is whether to spend 1–2 days on one new experiment. If so, CUSUM is the cheaper and cleaner test of *why* the IBM replay came out flat. The onset hazard is the more ambitious fix, and it requires reopening D16. Either way, the hours that move the grade most are the ones spent turning committed results into one diagram, one scorecard, one ladder and one honest real-data table, written by the student.

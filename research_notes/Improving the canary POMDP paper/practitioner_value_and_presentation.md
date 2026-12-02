# Practitioner value and presentation of the canary-rollout POMDP paper

Scope: (a) what SREs, release engineers and platform teams care about in canary analysis and how to state the project's results for them; (b) how to present the 4-6 page paper and its figures. Written 18 Nov 2026 from the repo's results (`results/iter5_findings.md`, `results/iter4_findings.md`, `figures/paper/iter5/`) plus web sources. Course rule: these are recommendations and structure only, not drafted paper prose.

Research limits in this session: `sre.google` and `blog.acolyer.org` could not be reached from the sandbox (network allowlist), so Google SRE book and workbook claims are cited through secondary copies and marked that way. Fetch the primary pages before citing them in the paper. About 17 tool calls were used, so some leads are listed under Gaps rather than checked.

## 1. What practitioners report as the real pain points of canary analysis

### Takeaway
Changes cause most outages, so practitioners care about catching bad releases. But the complaints they repeat are about *operating* canary analysis: configuring it takes a long iterative tuning effort, small or low-traffic canaries give meaningless statistics, and false alarms abort healthy rollouts and waste engineer time. This lines up with the project's strengths (speed, near-zero wrong rollbacks, small-traffic early stages) and with its weakness on real data (steady canary-vs-main offsets, GitLab alerts false 27-67% of the time).

### Cited findings
**Changes and deployments as an outage cause (data)**
- The Google SRE book's introduction says "SRE has found that roughly 70% of outages are due to changes in a live system." Its recommended fixes are progressive rollouts, fast and accurate problem detection, and safe rollback. Seen via secondary copies ([O'Reilly "Tenets of SRE"](https://oreilly.com/ideas/tenets-of-sre); [notes quoting the book](https://medium.com/@jerub/release-engineering-9b7f6a3f09f)). Fetch the primary text at sre.google before quoting it. This is Google's internal observation, not an industry survey.
- Google SRE Workbook Appendix C ("Results of Postmortem Analysis") breaks down postmortem triggers ([sre.google/workbook/postmortem-analysis](https://sre.google/workbook/postmortem-analysis)). A secondary site gives binary pushes 37% and configuration pushes 31% ([datainterview.com](https://www.datainterview.com/courses/site-reliability-engineering/safe-changes)). **Unverified:** the official page could not be fetched.
- Uptime Institute (survey data) names configuration or change-management failure as the most common cause of major network-related outages, at 50%; power is still the top cause of major outages overall, at 54% ([Network World summary](https://www.networkworld.com/article/3980366/networking-errors-pose-threat-to-data-center-reliability.html); [InfoWorld](https://www.infoworld.com/article/4181964/why-cloud-outages-are-such-a-stubborn-problem.html)). The 2023 survey put configuration or change management at 45% of networking outages ([PivIT summary](https://info.pivitglobal.com/blog/state-of-data-center-outages-2023)). Both are secondary summaries of an Uptime survey, and the two years are not directly comparable.
- DORA uses "change failure rate" as one of its four key delivery metrics. Elite performers are reported at about 5% or lower (secondary summaries of the 2024 report: [getdx](https://getdx.com/blog/2024-dora-report-summary-laura-tacho/), [RDEL](https://rdel.substack.com/p/rdel-68-what-are-the-latest-benchmarks)). The 2025 DORA programme reportedly retired the four performance tiers. Check the primary report before citing.
- Waze "estimates that canary releases can prevent a quarter of all incidents on their services, including most user-facing incidents." This is Waze's own estimate ([Google Cloud blog, Google and Waze lessons](https://cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze)).

**Configuration and tuning effort (practitioner opinion and experience)**
- "Configuring a canary is a non-trivial amount of work." "The hardest part of developing a canary configuration is adjusting the metrics and the weights you give them." "Coming up with a good canary config is a long, iterative process"; "you won't get it exactly right the first time" ([Google Cloud blog](https://cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze)).
- Lookout's account of moving to Kayenta says that finding the right metrics takes time and that too many metrics cause false positives (third-party post: [LaunchDarkly blog](https://launchdarkly.com/blog/increasing-deployment-safety-with-metric-based-canaries/)).

**Small canaries, low traffic and noise (practitioner guidance)**
- "A canary is only meaningful if you have traffic to measure." Google advises at least 50 time-series points per metric, so a canary analysis "might have to plan for … several hours" ([Google Cloud blog](https://cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze)).
- Compare against a fresh *baseline* deployment, not production instances, because "cache warmup time, heap size, load-balancing algorithms" skew the comparison (same source). This is the same mechanism as the steady 6-8% canary-slower offset in T1.
- Validate a canary config with both known-good and known-bad versions, and with A-A tests (canary = the production version) that "should always pass" (same source). This is a practitioner's version of the paper's false-alarm and per-health-state evaluation.
- Blog and tutorial sources (secondary, opinion): "A 1% canary with low traffic volume produces statistically meaningless metrics" ([OneUptime](https://oneuptime.com/blog/post/2026-02-26-argocd-automated-canary-testing/markdown)). In Flagger, "a single failed request can cause the success rate to drop below the threshold" at low traffic ([OneUptime, Flagger keeps rolling back](https://oneuptime.com/blog/post/2026-03-13-how-to-debug-flagger-canary-that-keeps-rolling-back/markdown)). Suggested fixes are a minimum-traffic threshold and "longer interval and higher count at low canary weights" ([progressive-delivery footguns](https://grokdatum.github.io/grokdevops-wiki/library/topics/progressive-delivery/footguns)), and returning "Inconclusive for manual review" ([OneUptime, Prometheus analysis](https://oneuptime.com/blog/post/2026-08-02-argo-rollouts-prometheus-analysis-results/markdown)). "Incorrect thresholds … can cause false positives (abort a healthy rollout) or false negatives" (same family of sources).

**False alarms cost real time (peer-reviewed industry paper)**
- Microsoft's Gandalf (NSDI '20) is an analytics service for safe deployment in Azure. Its paper states that "false alarms can stop innocent rollouts, and developers waste significant time and resources in investigating such false alarms." It reports 94.9% precision and 99.8% recall for the control plane ([USENIX NSDI '20 page](https://www.usenix.org/conference/nsdi20/presentation/li); [PDF](https://web.eecs.umich.edu/~ryanph/paper/gandalf-nsdi20.pdf); [Azure blog](https://azure.microsoft.com/en-us/blog/advancing-safe-deployment-with-aiops-introducing-gandalf/)).
- The project's own real data: of 355 user-facing GitLab.com canary alerts (2019-2026), 27-67% were not caused by a change (`results/iter5_findings.md` §7; source `reports/data-search-2026-11-17-gitlab.md`).

### Inferences
- **Practitioners' four units:** wrongly rolled-back healthy releases (false alarms), bad releases shipped (misses), minutes to full rollout, and user-facing outage minutes. The project already measures all four (`results/iter5_findings.md` §1). Lead with them, and put the reward score second.
- **Two complaints map onto the result:**
  - **"Tuning is a long, iterative process":** the paper compares against *tuned* rules, and the documented defaults lose by 7-14 outage-min per 100 releases. The paper can note that SARSOP needs no threshold tuning. It needs a noise model instead, and T1 shows that this model is the hard part.
  - **"Low traffic makes canary statistics meaningless":** this is where a belief model should help most, because it pools evidence across windows and stages instead of judging each window alone. The `information_by_stage` figure and the sweep's largest margins (heavy error wobble, s 0.64-0.93) support this directly.
- **The GitLab 27-67% false-alert figure is evidence that the field's false-alarm problem is real and large.** Frame it as motivation and as a known gap in the simulator, not only as a failed test.
- **Change-related outages are common, so a few tenths of an outage-minute per 100 releases matters at scale.** Scale the per-100-release numbers to a realistic deploy volume (see section 2) instead of leaving them abstract.

### Gaps
- No primary SREcon or KubeCon talk abstract on canary false positives was retrieved. Searching the [USENIX SREcon archive](https://www.usenix.org/srecon) (e.g. "canary", "progressive delivery") is a short follow-up. One SREcon19 APAC slide deck appeared in search ([Menezes slides](https://www.usenix.net/sites/default/files/conference/protected-files/srecon19apac_slides_menezes.pdf)) but was not read.
- No upstream Argo Rollouts or Flagger GitHub issue specifically about false rollbacks at low traffic was found; the low-traffic claims above come from secondary blogs.
- No quantitative survey of how often teams *wrongly* roll back healthy releases was found. GitLab's alert data (in the repo) is the best number available.
- The Netflix Tech Blog Kayenta post (2018) was not fetched. The [Google Cloud Kayenta announcement](https://cloud.google.com/blog/products/gcp/introducing-kayenta-an-open-automated-canary-analysis-tool-from-google-and-netflix) is the citable primary for Kayenta's motivation.

## 2. How to express the results for practitioners, and what deliverable makes the work usable

### Takeaway
Practitioners need something they can act on: (1) a per-stage decision table distilled from the SARSOP policy, written as "hold, progress or roll back given this many flagged windows" or as belief thresholds; (2) results in their units, scaled to a deploy volume; (3) an explicit "when does this matter" section built from the sweep: small canaries, noisy errors, a costly wait. VIPER is precedent for turning an opaque policy into a small, checkable decision tree.

### Cited findings
- VIPER (Bastani, Pu, Solar-Lezama, NeurIPS 2018) extracts decision-tree policies from a trained policy, using the oracle's Q-function, a DAgger-style method. The trees matched the original policy's performance and could be verified formally, at under 1,000 nodes in its tasks ([NeurIPS proceedings](https://proceedings.neurips.cc/paper/2018/hash/e6d8545daa42d5ced125a4bf747b3688-Abstract.html); [arXiv 1805.08328](https://arxiv.org/abs/1805.08328v2)).
- Practitioner tools already speak in thresholds, intervals and failure counts: Flagger's success-rate threshold and Argo's `interval`, `count` and `failureLimit` are the knobs blog guides tell users to tune ([progressive-delivery footguns](https://grokdatum.github.io/grokdevops-wiki/library/topics/progressive-delivery/footguns); [OneUptime Flagger](https://oneuptime.com/blog/post/2026-03-13-how-to-debug-flagger-canary-that-keeps-rolling-back/markdown)). The Kayenta judge reports a score with pass and marginal thresholds ([Spinnaker canary judge docs](https://spinnaker.io/docs/guides/user/canary/judge)).
- Google recommends running a new canary analysis in a non-blocking branch or behind a manual-judgment stage first, then removing those stages to automate ([Google Cloud blog](https://cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze)). This is an adoption path for an advisory POMDP recommender.
- Repo evidence for a distilled rule:
  - The B7 belief-threshold rule (roll back when the Bayes estimate of "bad" passes θ) is often the second-best policy, and touches SARSOP's Pareto curve at one point.
  - Most of the lead over industry rules comes from "using the belief at all" (`results/iter4_findings.md` §2.2).
  - SARSOP's policy maps (`figures/paper/iter5/policy_maps.png`) show a simple structure per stage: progress near "healthy", hold in a middle band, roll back along the bottom edge, and the rollback region grows at 25-50%.

### Inferences (recommendations)
- **Deliverable 1: a per-stage decision table** (one table, about 5 rows × 3 columns). For each stage (1, 5, 10, 25, 50%), give the belief thresholds where SARSOP switches from progress to hold to rollback. Better still, translate them into "consecutive flagged windows" counts under the main noise model. Practitioners can map that onto Flagger's `threshold` or Argo's `failureLimit` and `count`.
  - **Check:** report how much of SARSOP's margin the table keeps, i.e. evaluate it as one more policy on the same seeds. The project already has the evaluation harness, so this is cheap. VIPER is the citation precedent. A shallow decision tree fitted to (stage, belief) → SARSOP action is a cheap version, since the belief is 3-D.
- **Inference not verified in this session: ACAS X as precedent.** The course textbook's own flagship example of a POMDP/MDP-derived *lookup table* deployed in practice is ACAS X aircraft collision avoidance. Check the textbook's introduction (`docs/dm.pdf`) for the exact citation. It would strengthen the "solve offline, ship a table" framing.
- **Deliverable 2: express margins per realistic deploy volume.** For example: "for a team shipping N releases a week, SARSOP saves X engineer-minutes of waiting and Y wrongly rolled-back releases a year." The inputs are all in `iter5_findings.md` §1: 6-7 minutes faster per healthy release, 0.1% vs 0.2% wrong rollbacks, 2% vs 6-11% mild bugs shipped. Keep the conversion transparent (one table row), and use outage-minutes rather than dollars, unless a cost-per-outage-minute source is cited. None was found here (see Gaps).
- **Deliverable 3: a "when it matters" box or figure** built from the sweep.
  - **Large advantage:** heavy error wobble, P(bad) higher, waiting costly.
  - **Tie:** clean error counts, no latency drift, mild bugs nearly free.
  - **Fragile:** a wrong healthy baseline or a steady canary offset (the iteration 3 and 5 wrong-model results).

  This turns the robustness sweep into deployment guidance, which practitioners value more than a single headline.
- **State the operational precondition plainly.** The policy needs a calibrated noise model per service, and a steady canary-vs-main offset breaks it (T1). That matches Google's "compare against a fresh baseline, not production" advice, so cite that advice as the practitioner-side fix.

### Gaps
- No direct precedent was found of a POMDP policy being distilled into Argo or Flagger configuration. The closest are VIPER (RL to decision tree), and ACAS X, which was not verified here.
- No credible source was found for the dollar cost of an outage-minute. Avoid dollar figures unless one is added, e.g. from a cited Uptime or ITIC survey; none was retrieved here.

## 3. Figures and paper layout for clarity and impact

### Takeaway
Lead with one hero figure that a practitioner understands in five seconds: the speed-vs-harm Pareto plot, simplified, or a two-panel "what each policy does" bar chart in practitioner units. Add a system diagram of the rollout POMDP on page 1 or 2, and move the denser figures (policy simplices, information per stage, regret) to support roles or the appendix.

### Cited findings
- Ten Simple Rules for Better Figures (Rougier, Droettboom, Bourne, PLoS Comput Biol 2014) recommends:
  - know the audience and the message before drawing;
  - adapt the figure to the medium (page vs screen);
  - write captions that explain how to read the figure;
  - avoid software defaults;
  - use colour deliberately;
  - avoid misleading presentation;
  - remove "chartjunk".

  ([PMC4161295](https://pmc.ncbi.nlm.nih.gov/articles/PMC4161295); companion code on [Zenodo](https://zenodo.org/records/33654).)
- Current figures in `figures/paper/iter5/`: `pareto`, `policy_maps`, `belief_traces_drift_{0.0373,0.0746}`, `information_by_stage`, `sweep_margins`, `misspec_regret`, `cost_margins`, `real_false_alarms`. Viewed this session:
  - **`pareto`:** two panels; grey cloud of 450 rule settings, black frontier, blue SARSOP curve, orange tool defaults, dashed silent-bug floor.
  - **`policy_maps`:** 2×5 ternary simplices.
  - **`belief_traces`:** 20 healthy vs 20 mild-bug releases.

### Inferences (recommendations; review of the existing figures)
- **Hero figure options:**
  - **A, the Pareto plot (best "argument" figure).** It answers "is SARSOP better or just tuned to a different taste?" Simplify it for page 1:
    - one panel (drift 0.0373, as measured), with the other in the appendix;
    - zoom the x-axis to about 20-60 min and the y-axis to about 0-10;
    - drop the coin-flip legend entry if it is not visible at that zoom;
    - label the three or four named points directly rather than through a legend (Rougier: captions and direct labels);
    - add a "better" arrow toward the lower-left.

    The current figure carries about 8 legend entries and two dense annotations. That is fine in the body but heavy as the first figure.
  - **B, a practitioner "scorecard" bar chart.** Four small panels: % healthy wrongly rolled back, % mild bugs shipped, minutes to ship, outage-min per 100 releases. Show SARSOP, best tuned rule (SPRT), best documented default, and B7, with 95% intervals, split by true health state. This shows the table in `iter5_findings.md` §1 at a glance, and matches CLAUDE.md's "measurable units" rule. **It is missing today.**
  - **Recommendation:** B as figure 1 (or a compact table), A as the main analytical figure.
- **Missing: a system diagram** (high priority for a 4-6 page paper). Show the rollout as a strip of stages 1→5→10→25→50→100%. At each stage: telemetry windows → discretised flags → Bayes belief over {healthy, mild, critical, silent} → action {progress, hold, rollback}. Show RolledBack and 100% as absorbing states, and mark where each baseline family plugs in (raw-telemetry thresholds vs belief). This fixes the POMDP formulation in the reader's mind and helps graders check the course requirements.
- **`policy_maps` (ternary simplices):** accurate but hard for non-experts.
  - Keep one row (the main drift) in the body, with a caption that teaches how to read a simplex: "each corner = certain of that health".
  - Pair it with the distilled per-stage table (section 2) so the reader gets both the picture and the rule.
  - The visible structure (the rollback band thickens from 25%) is a good "explain the policy" message: early stages are cheap to wait at, late stages expose many users.
- **`belief_traces`:** a good intuition figure, showing a healthy release staying low and mild bugs rising within 10-20 minutes.
  - Consider overlaying the same releases' SPRT decision times (or B1's) on the same axes. That shows *why* SARSOP is faster, a direct visual cause for the 26 vs 33 minute result.
  - One drift is enough in the body.
- **`sweep_margins` + `misspec_regret` + `cost_margins`:** robustness evidence. Use one combined "forest plot" style figure (margin ± 95% interval, a zero line, rows grouped by sweep, wrong-model and price) if space is tight, and colour ties differently from wins. This shows "wins 22/24, 24/26, 18/18, never loses" in one glance.
- **`real_false_alarms`:** keep it in the body, next to the real-data section (see section 4).
- **`information_by_stage`:** supports the "small canaries carry little information" argument. Use it in the motivation or the method, or move it to the appendix if space is short.
- **General rules for the paper:**
  - same colour for SARSOP in every figure (blue now), same for the best tuned rule (black diamond now), same for defaults (orange triangles now) — already mostly consistent;
  - axis labels in practitioner units, as now;
  - every caption states the takeaway in one sentence, then how to read the figure (Rougier rule 4).
- **Suggested page layout (structure only):**
  - p1: motivation in practitioner terms (change-caused outages, false-alarm cost, low traffic), the system diagram, and the scorecard figure;
  - p2: POMDP formulation and calibration;
  - p3: baselines (tuned real-tool logic) and the evaluation protocol (paired seeds, pre-registration);
  - p4: the Pareto plot, a robustness forest plot, and "when it matters";
  - p5: real data (T1-T4) as a validation of the model's assumptions, the distilled table, and limitations;
  - p6: conclusion and AI disclosure.

### Gaps
- Tufte's principles were not fetched this session; Rougier et al. covers the same ground (data-ink, chartjunk) with a free, citable source.
- No empirical study of "hero figure" effectiveness in applied ML/decision-making papers was found; the hero-figure advice above is opinion, informed by Rougier's audience-and-message rules.

## 4. How to frame the neutral and negative real-data results

### Takeaway
Present the real-data tests as a pre-registered check of the model's *assumptions* that found a specific, actionable gap: a steady canary-vs-main latency offset, and real false-alert rates far above the simulated ones. Do not present them as a failed replication of the simulated win. Pre-registration, the paired intervals and the wrong-model results that already score the offset world are what make the simulated claims credible.

### Cited findings
- Google's own guidance names the mechanism behind T1: production comparisons are skewed by "cache warmup time, heap size, load-balancing algorithms", so compare the canary against a fresh baseline ([Google Cloud blog](https://cloud.google.com/blog/products/devops-sre/canary-analysis-lessons-learned-and-best-practices-from-google-and-waze)).
- Gandalf frames false alarms as a first-class cost, alongside misses ([NSDI '20](https://www.usenix.org/conference/nsdi20/presentation/li)).
- Repo facts (`results/iter5_findings.md`):
  - **T1:** the error channel is calibrated (ratio 0.9); the latency channel is not, because of a steady 6.0-7.7% offset.
  - **T2 (IBM):** a tie with Flagger's default at equal false alarms, and every policy detects little.
  - **T3 (Firefox):** undecidable without usage numbers.
  - **T4 (GitLab):** 27-67% of real alerts are false vs 0-2% of SARSOP's simulated rollbacks.
  - The wrong-model run already scores a "canary 5.3% slower" world: a tie at drift 0.0373, a win at 0.0746.
  - The fit and test rules were committed before the fit (0ecb7f8).

### Inferences (recommendations)
- **Structure the real-data section as a table of "assumption tested → result → what it means"**, not as a scoreboard.
  - T1 confirms the error model and finds the offset.
  - T2 shows that whole-fleet incidents are invisible to any canary comparison. This is a known limit of canarying, not of the POMDP.
  - T3 shows that counts without exposure cannot be judged; the same lesson as the low-traffic practitioner complaint.
  - T4 quantifies how much noisier real alerting is than the simulator.
- **Emphasise pre-registration and "no losses" honestly.** Pre-registered tests that came back neutral are evidence that the author did not tune the evaluation to win. Say what was pre-registered and what was post hoc (D37, D55). This also shows the course's "policy validation" theme (textbook ch. 14).
- **Turn the gap into the paper's main practitioner lesson:** model-based canary analysis is only as good as its healthy-baseline model. The simulated advantage (faster ships, fewer wrong rollbacks) is available if the per-release offset is modelled or removed. A fresh baseline deployment does that, as Google recommends. Name a per-release offset term as concrete future work; it is already in the iteration 5 caveats.
- **Avoid overclaiming in the abstract and headline.**
  - Say "in a simulator calibrated to production noise" every time the 26-vs-33-minute number appears.
  - Put the real-data tie in the abstract too. Reviewers trust a paper more when the abstract already contains the limitation.
- **Present the IBM tie with its context:** at an equal false-alarm rate, SARSOP is among the most conservative policies (fewest false alarms of any policy that detects anything at drift 0.0746). That is a practitioner-relevant property, given the alert-fatigue evidence in section 1, but say it is descriptive.

### Gaps
- No published guidance specific to framing null results in applied-ML or systems venues was retrieved this session. The advice above is inference from the pre-registration logic and the course's validation chapter. A citable source (e.g. the literature on pre-registration in ML) could be added if wanted.

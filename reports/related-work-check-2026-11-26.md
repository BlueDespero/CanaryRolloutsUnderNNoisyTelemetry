# Related-work check: canary rollout as a POMDP (2026-11-26)

Method and limits: web search (6 queries plus 3 verification searches). arxiv.org and other
hosts did not resolve from this session (getaddrinfo ENOTFOUND), so NO paper was opened in full.
Every item below rests on search-result snippets/summaries (title, abstract-level text) unless
stated. "Snippet" = seen only in a search summary. Notes only, not paper prose.

## 1. Closest work (staged rollout as a decision problem)

1. Pritchard, Nagaraju, Fiondella. "Automating Staged Rollout with Reinforcement Learning",
   arXiv:2204.02189 (2022); also a conference-proceedings record at UMass Dartmouth, and an
   ASE 2024 poster "Automating Staged Rollout during Software Development with Q learning"
   (venue details UNVERIFIED). Models staged rollout as a non-stationary MDP; multi-objective
   Q-learning with UCB exploration trades feature-delivery speed against downtime from latent
   defects. CLOSEST in spirit (staged rollout + speed vs harm tradeoff) but an MDP, no hidden
   health/belief, no telemetry model. Evidence: snippet only (three separate summaries agree).
2. "Safely and Quickly Deploying New Features with a Staged Rollout Framework Using Sequential
   Test and Adaptive Experimental Design", arXiv:1905.10493 (2019). Authors UNVERIFIED (not shown).
   Sequential test monitors metrics, adaptive ramp-up chooses stages; "Markov decision process"
   appears among index terms; RL named as future direction. Adjacent. Snippet only.
3. Li, Mao, Bojinov (authors per search summary, UNVERIFIED). "Balancing Risk and Reward: An
   Automated Phased Release Strategy", arXiv:2305.09626 (2023). Bayesian posterior sets the
   release percentage per stage under a risk budget. Adjacent (staged release, Bayesian, not a
   POMDP/policy-optimisation over hold/rollback). Snippet only.
4. Iter8, SoCC 2021 (authors/title wording UNVERIFIED; PDF at bu.edu/peaclab). Bayesian learning and
   multi-armed-bandit traffic routing toward a canary meeting SLOs. Adjacent/context. Snippet only.

## 2. Sequential testing for canaries

5. Lindon, Sanden, Shirikian. "Rapid Regression Detection in Software Deployments through
   Sequential Testing", arXiv:2205.14762 (2022; KDD venue UNVERIFIED). Netflix; always-valid
   (mSPRT-family) sequential tests with p-values and a stopping rule for practical equivalence,
   built around Kayenta-style canary analysis. Same decision setting, frequentist testing not a
   POMDP; the natural comparator for SPRT/CUSUM baselines. Snippet only.
6. Lindon, Malek. "Anytime-Valid Inference for Multinomial Count Data", NeurIPS 2022
   (proceedings page seen in search; arXiv:2011.03567). Context for count-data sequential tests.
7. Johari, Koomen, Pekelis, Walsh. "Always valid inference" (Operations Research). Author list and
   year from memory; NOT surfaced by search. UNVERIFIED.
8. Kayenta (Google/Netflix), launch blog "Introducing Kayenta: An open automated canary analysis
   tool from Google and Netflix", Google Cloud blog, 2018. Context; baseline source. Snippet only.
9. Li, Cheng, Hsieh, Dang, Huang et al. "Gandalf: An Intelligent, End-To-End Analytics Service
   for Safe Deployment in Large-Scale Cloud Infrastructure", NSDI 2020
   (usenix.org/conference/nsdi20/presentation/li). Azure; global watchdog issues no-go
   decisions (reported 92.4% precision/100% recall data plane). Context/adjacent (anomaly
   gating, no explicit sequential decision model). Full author list UNVERIFIED. Snippet only.
10. Bayesian decision-theoretic A/B testing, arXiv:1710.03410 (authors UNVERIFIED). Context.
11. Bayesian optimum stopping rule for software release (OPSEARCH, 2019, isical.ac.in digital
    commons; authors UNVERIFIED). About when to stop testing/ship, not canaries. Context.

## 3. Change-point detection (context only)

12. Daly et al. "The Use of Change Point Detection to Identify Software Performance Regressions
    in a Continuous Integration System", ICPE 2020 (MongoDB; research.spec.org p67). Snippet only.
13. Fleming et al. "Hunter: Using Change Point Detection to Hunt for Performance Regressions",
    ICPE 2023, arXiv:2301.03034 (DataStax; Henrik Ingo on both papers). Snippet only.
    Mozilla Perfherder / Otava: not searched in detail; no citation given.

## 4. RL / bandits for deployment

14. arXiv:2503.22595 (2025), multi-armed bandits for ML model deployment in MLOps; title wording
    only approximate, authors UNVERIFIED. Context.
15. arXiv:2003.12808 "Towards Automating the AI Operations Lifecycle" (2020); mentions bandits
    for rollback decisions. Context. Authors UNVERIFIED.
16. arXiv:2611.02251 "Retrain, Alert, or Rollback? A Three-Response Decision Framework for
    Production ML Under Concept Drift" (Nov 2026). Canary as a typed transition in a state
    machine; search summary says not a POMDP. Adjacent (very recent; check it before citing
    novelty). Snippet only.

## 5. Explicit "POMDP" + canary/rollout/deployment/rollback

Searches for "POMDP" with canary, rollout, deployment, release, rollback returned nothing
relevant (only Bertsekas-style "rollout" = RL lookahead, unrelated). No thesis, workshop paper or
preprint found. Absence in a web search of this size is not proof; Google Scholar, Semantic
Scholar, ACM DL and IEEE Xplore were not queried directly.

## (a) Verdict on the novelty claim

NOT safe as stated ("first POMDP formulation"): searches are shallow and blocked from arXiv, and
closely related MDP/RL (item 1) and Bayesian/sequential (items 2,3,5) staged-rollout work exists.
SAFE IF HEDGED. What the hedge must cover (the wording is the student's, by course rule D7):
- it is limited to the work found ("to our knowledge");
- it names the three nearest families: MDP/Q-learning staged rollout [Pritchard et al.],
  sequential testing for canaries [Lindon et al.] and Bayesian phased release [Li et al.];
- the claimed difference: none of them models progress/hold/rollback as a POMDP with a
  belief over hidden release health.

Before
submission, rerun a Scholar/Semantic Scholar search for "POMDP" + deployment/rollout/release and
open items 1, 2, 3, 16 to confirm they do not model partial observability.

## (b) Papers to cite (BibTeX, verified fields only; "verified" = seen in search results, not opened)

@misc{pritchard2022staged,
  author = {Pritchard, Shadow and Nagaraju, Vidhyashree and Fiondella, Lance},
  title = {Automating Staged Rollout with Reinforcement Learning},
  year = {2022},
  eprint = {2204.02189},
  archivePrefix = {arXiv}
}

@misc{lindon2022rapid,
  author = {Lindon, Michael and Sanden, Chris and Shirikian, Vaché},
  title = {Rapid Regression Detection in Software Deployments through Sequential Testing},
  year = {2022},
  eprint = {2205.14762},
  archivePrefix = {arXiv}
}

@inproceedings{lindon2022multinomial,
  author = {Lindon, Michael and Malek, Alan},
  title = {Anytime-Valid Inference for Multinomial Count Data},
  booktitle = {Advances in Neural Information Processing Systems},
  year = {2022}
}

@inproceedings{li2020gandalf,
  title = {Gandalf: An Intelligent, End-To-End Analytics Service for Safe Deployment in Large-Scale Cloud Infrastructure},
  booktitle = {17th USENIX Symposium on Networked Systems Design and Implementation (NSDI 20)},
  year = {2020},
  url = {https://www.usenix.org/conference/nsdi20/presentation/li}
}

@misc{stagedrollout2019sequential,
  title = {Safely and Quickly Deploying New Features with a Staged Rollout Framework Using Sequential Test and Adaptive Experimental Design},
  year = {2019},
  eprint = {1905.10493},
  archivePrefix = {arXiv}
}

@misc{phasedrelease2023,
  title = {Balancing Risk and Reward: An Automated Phased Release Strategy},
  year = {2023},
  eprint = {2305.09626},
  archivePrefix = {arXiv}
}

@inproceedings{daly2020changepoint,
  author = {Daly, David and others},
  title = {The Use of Change Point Detection to Identify Software Performance Regressions in a Continuous Integration System},
  booktitle = {ICPE},
  year = {2020}
}

@misc{fleming2023hunter,
  author = {Fleming, Matt and others},
  title = {Hunter: Using Change Point Detection to Hunt for Performance Regressions},
  year = {2023},
  eprint = {2301.03034},
  archivePrefix = {arXiv}
}

Fill in missing authors (items 2, 3, Gandalf full list) from the papers themselves before use.

## Verification by the main session (26 Nov 2026)

The search agent could not open arxiv.org. The main session checked the six arXiv items on
their arXiv abstract pages: title, authors and date from the citation metadata, and the
abstract read. All six exist as described.

| arXiv id | Title | Authors (from arXiv) | Date |
|---|---|---|---|
| 2204.02189 | Automating Staged Rollout with Reinforcement Learning | Shadow Pritchard, Vidhyashree Nagaraju, Lance Fiondella | 2022-04-01 |
| 1905.10493 | Safely and Quickly Deploying New Features with a Staged Rollout Framework Using Sequential Test and Adaptive Experimental Design | Zhenyu Zhao, Mandie Liu, Anirban Deb | 2019-05-25 |
| 2305.09626 | Balancing Risk and Reward: An Automated Phased Release Strategy | Yufan Li, Jialiang Mao, Iavor Bojinov | 2023-05-16 |
| 2205.14762 | Rapid Regression Detection in Software Deployments through Sequential Testing | Michael Lindon, Chris Sanden, Vaché Shirikian | 2022-05-29 |
| 2611.02251 | Retrain, Alert, or Rollback? A Three-Response Decision Framework for Production ML Under Concept Drift | Ali Sadeghian, Alireza Shafaei, Hamid Hadibeik, Babak Hossein Khalaj | 2026-11-01 |
| 2301.03034 | Hunter: Using Change Point Detection to Hunt for Performance Regressions | Matt Fleming, Piotr Kołaczkowski, Ishita Kumar, Shaunak Das, Sean McCarthy, Pushkala Pattabhiraman, Henrik Ingo | 2023-01-08 |

What the abstracts confirm:
- **2611.02251** is about ML model drift. RAR is a state machine with explicit triggers,
  and it uses a two-stage canary only as a promotion gate. It is not a POMDP over release
  health, so it does not threaten the claim, but it is a recent neighbour worth one line.
- **2204.02189** is multi-objective reinforcement learning for staged rollout. It is the
  closest formulation in spirit, but it has no hidden-health belief.
- **2305.09626** chooses the release percentage per stage of a phased A/B release
  (Bayesian). It concerns treatment effects, not progress/hold/rollback under hidden
  health.

Still unchecked: the venues of these papers (they may have been published after arXiv),
Gandalf's full author list, and a Google Scholar search on "POMDP" combined with "canary"
or "deployment". The hedged wording above stays the safe choice.

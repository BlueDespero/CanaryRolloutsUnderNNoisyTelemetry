# Data search, 25 Nov 2026: provenance of synthetic sources

Result: no real labelled canary telemetry was found by following citations. Every source checked is synthetic or a testbed, or it is closed. Several hosts were blocked, so parts of the plan were not completed (see Blocked).

## Leads

| Dataset | Real or synthetic | Labels? | Size | Licence | Reachable? |
|---|---|---|---|---|---|
| Kayenta AI-judge benchmark (Zenodo 24021904) | Synthetic, seeded generator, not calibrated on real data | Yes, PASS/FAIL per scenario, 9 families | 343 MB unpacked (200 MB zip) | CC BY 4.0 | Yes (already local). Useless as evidence about real noise. |
| RCAEval RE1/RE2/RE3 (Zenodo 14504480) | Testbed: fault injection into Online Boutique, Sock Shop, Train Ticket under load generators | Yes, root-cause service and fault type, not canary good/bad | RE1 31-280 MB per system; RE2 0.25-2.8 GB; RE3 100-240 MB | CC BY 4.0 | API reachable; files not downloaded |
| Gandalf (NSDI 2020, Microsoft) | Real Azure production, closed | Internal | none released | n/a | Paper PDF blocked; nothing public found |
| Google Canary Analysis Service (CACM/ACM Queue) | Real production, closed; describes design only | no | none | n/a | cacm.acm.org, sre.google blocked by DNS or proxy; search snippets only |
| Meta, LinkedIn, Uber, Alibaba change-management papers | Not searched (see Dead ends) | - | - | - | - |

## 1. Kayenta AI-judge benchmark: synthetic, not fitted to real data

- Generator header, tools/eval_dataset.py: "Parametric, seeded, labelled evaluation dataset for the canary-judge study."
- README (data/kayenta_judge/sw/.../README.md): "The evaluation dataset is generated, not recorded: 31 samples per series over a 30-minute window, from a per-instance seeded RNG". The README says a real service needs four changes and "one capability is lost".
- Baselines are hard-coded: latency 0.200 s with noise 0.008 (4%), memory 600 MiB with noise 6 MiB (1%), errors 0.50/s with noise 0.02 (4%). These are labelled "realistic Prometheus names" only for the metric names; no source is cited for the levels or noise.
- grep of README, PROVENANCE.md, CHANGELOG.md, analysis/FACTS.md and zenodo.json for real/production/calibrat/trace found no dataset the generator was fitted to. The "production" hits are the Kayenta judge's own production constants (tolerance 0.25, confidence 0.98, allowedIncrease 1.05).
- One real-world element: analysis/area-F replays the examples posted in Spinnaker issue #6278 (https://github.com/spinnaker/spinnaker/issues/6278), small hand-posted arrays of numbers (n=20-30) showing Kayenta verdicts on heal-over and variance cases. These are anecdotes about the judge, not telemetry from releases.
- The paper's arXiv page was not found (arXiv API blocked; WebSearch returned nothing for the title). The Zenodo record is 10.5281/zenodo.24021904 (published 2026-11-06, CC BY 4.0), software archive 10.5281/zenodo.22553878.
- Verdict: do not cite as real noise. Its only use is as a second labelled synthetic benchmark.

## 2. RCAEval and similar testbeds: testbeds, no production data

- Source: https://arxiv.org/pdf/2412.17015 and https://zenodo.org/api/records/14504480 (licence "cc-by-4.0").
- Zenodo files (bytes): RE1-SS 79,089,075; RE1-OB 30,966,778; RE1-TT 279,663,965; RE2-OB 1,191,025,569; RE2-TT 2,801,345,134; RE2-SS 245,629,018; RE3-OB 190,838,064; RE3-SS 101,485,651; RE3-TT 241,715,689.
- Paper text: "covering 11 fault types observed in real-world failures"; the systems "emulate real-world complexity"; "While no single system can fully capture the diversity of realworld environments". So the fault types are modelled on real failures, but the telemetry is from load generators on a Kubernetes cluster: a testbed, with no production traffic.
- Labels are the injected root cause and time, not a bad-release flag. RE1-OB (31 MB) is the only file under 100 MB besides RE1-SS (79 MB) and RE3-SS (101 MB, just over). Metrics are at a coarse step and have a fault window, so they could give healthy-versus-faulty windows, but the noise is from a lab load generator.
- Not checked: the file contents, and whether Train Ticket or Sock Shop papers cite real data (they are application benchmarks).

## 3. Industry papers: data closed

- Gandalf (https://www.usenix.org/conference/nsdi20/presentation/li): per search summary, "running in production in Microsoft Azure for more than 18 months", precision 92.4% and recall 100% (data plane), 94.9% and 99.8% (control plane). Real production, but no dataset release was found on the Microsoft Research or USENIX pages (the Microsoft page loaded but had no data link; the PDF host was blocked). Treat as closed.
- Google CAS (https://research.google/pubs/canary-analysis-service/): "evaluates hundreds of thousands of production changes every day"; at least five minutes of data per verdict. Search results show no evaluation dataset or numbers.
- Netflix Kayenta: open-source code only; the repository carries no production metrics. Not fetched beyond the benchmark's copy of nine source files.
- Meta, LinkedIn, Uber, Alibaba: not searched, time went on blocked hosts. This is a gap.

## Dead ends and blocked

- Blocked or unresolvable from this session: cacm.acm.org, blog.acolyer.org, www.usenix.org (PDF), azure.microsoft.com, export.arxiv.org (API). arxiv.org/pdf, zenodo.org, raw.githubusercontent.com and microsoft.com/research worked.
- The Kayenta-paper arXiv listing could not be found.

## Next steps

1. Ask for the blocked hosts above if the Gandalf and CAS figures matter (they would only give published aggregate rates, not data).
2. Optionally pull RE1-OB (31 MB) as a fault-injection testbed sample, labelled as such.
3. Search Meta, LinkedIn, Uber and Alibaba change-management papers; none checked.

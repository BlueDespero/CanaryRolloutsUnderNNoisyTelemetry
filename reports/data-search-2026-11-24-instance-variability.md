# Instance-to-instance performance variability: is a steady 6-8% canary offset normal?

Date: 2026-11-24. Question: the healthy canary's latency sits a steady 6-8% from the baseline's on Wikimedia, though both run the same code. Is a fixed offset of that size normal between identical machines?

Sources read as full text (arXiv PDFs, pulled to a scratch folder, not committed): Leitner and Cito, Duet, Uta et al. Abstracts and related-work passages were read for the others.

## Table

| Study | Setting | Metric | Between-instance spread | Steady or fluctuating | Link |
|---|---|---|---|---|---|
| Leitner and Cito, "Patterns in the Chaos" (ACM TOIT 2016; arXiv preprint 1411.2429) | Isolated runs on EC2, GCE, Azure, SoftLayer; 15 instances per configuration; about 500 measurements each | Relative standard deviation (cRSD) of pooled measurements per configuration, CPU / Java / memory / IO | CPU-bound on EC2 m3.large 0.13%, c3.large 0.21%, i2.xlarge 0.12%; EC2 m1.small 12.81%; Azure Small 18.23%; GCE 0.1 to 2.5%. Java benchmark: EC2 m3.large 7.22%, c3.large 6.42%, i2.xlarge 8.44%; GCE 7-10%; Azure 8-62% | Between instances, mostly no trend. Paper: "there are slow and fast, as well as stable and unstable instances" (IO example: one instance "almost twice as high" as another, same configuration). Within-instance CPU is stable | https://arxiv.org/abs/1411.2429 |
| Leitner and Cito (same paper), time-of-day and day-of-week | Same runs | Share of instance pairs with significant differences | Time of day and day of week: "unable to discover a clear impact" | Not time-varying in a clear way | https://arxiv.org/abs/1411.2429 |
| Duet benchmarking (ICPE 2020; arXiv 2001.05811) | Two workloads run side by side on one cloud instance, A/A checks on AWS m5, m5a, t3, GitLab CI, Travis CI | Confidence-interval width of the mean ratio between identical workloads; whole-run min-max range of execution time | Bare-metal idle server: min-max range about 16% of mean; public cloud: about 150% (Fig. 1). Related-work passage (not our data) reports 10-20% CPU and up to 270% memory variability between same-type instances, and about 15% between instances with the same CPU model | Fluctuating within a run; Duet's remedy is to run the two arms in parallel so both see the same interference | https://arxiv.org/abs/2001.05811 |
| Uta et al., "Is Big Data Performance Reproducible in Modern Cloud Networks?" (NSDI 2020; arXiv 1912.09256) | Network bandwidth on HPCCloud, Google Cloud, EC2; week-long tests | Coefficient of variation (CoV) of 10-second bandwidth averages; token-bucket allowance | CoV 5-30% (Google 1-8 core), 10-30% and 5-30% (HPCCloud); about 3x and 7x between access patterns. Token-bucket parameters "not always consistent for multiple incarnations of the same instance type" | Fluctuating (consecutive 10 s samples move up to 33% HPCCloud and 114% Google). Network, not CPU; a sanity check only | https://arxiv.org/abs/1912.09256 |
| Schad et al., "Runtime Measurements in the Cloud" (VLDB 2010) | EC2 micro-benchmarks over time | Variance across instances and over time | Not read: vldb.org refused (HTTP 403 at CONNECT) | Not read | https://www.vldb.org/pvldb/vol3/R29-p1-schad.pdf (blocked) |
| Laaber, Scheuner, Leitner, "Software microbenchmarking in the cloud. How bad is it really?" (EMSE 2019) | Go and Java micro-benchmarks on cloud CI/VMs | Run-to-run and instance-to-instance variability of benchmark results | Not located: arXiv search returned no match; publisher hosts refused. Not read | Not read | Not located |
| Google "The Tail at Scale" (CACM 2013); Google-Wide Profiling (CACM 2010) | Fleet-wide latency and profiling | Latency tail and machine-to-machine differences | Not read: cacm.acm.org and research.google refused (HTTP 403 at CONNECT) | Not read | blocked |
| ACM DL (Duet paper and others) | dl.acm.org | | Refused (HTTP 403); Duet read from arXiv instead | | blocked |
| PeerJ preprints | peerj.com | | Refused (HTTP 403) | | blocked |

Other arXiv search hits (2212.09515, 1511.02960, 1611.04167, 1906.10664) are about microbenchmark suites, tail latency scheduling or stragglers. None gives instance-to-instance numbers for identical machines, so they were not read further.

Not reached: usenix.org (the NSDI 2020 PDF was used via arXiv instead) and export.arxiv.org (refused).

## Verdict

**A steady 6-8% offset between a healthy canary and a baseline on identical instance types is plausible, but at the high end of what the published data shows for CPU-bound code and within range for memory-, JVM- or IO-heavy code.**

- Instances of one type are often very alike for pure CPU work: Leitner and Cito measured CPU-bound cRSD of 0.12-0.21% on EC2 m3.large, c3.large and i2.xlarge, and 0.1-2.5% on GCE. On those machines a steady 6-8% CPU-bound offset would be unusually large. Their explanation is that the same CPU model is served; the paper reports the exact same CPU model in more than 97% of EC2 m1.small runs.
- Java and memory-heavy work is much less uniform: Java cRSD 5-10% on EC2 and GCE, memory up to 12% on EC2 c3/i2, 8-17% on Azure. A 6-8% steady offset falls inside that band.
- Heterogeneous fleets are the main source of a fixed offset. Leitner and Cito found 12.8% CPU spread on EC2 m1.small and 18% on Azure Small, where the served CPU model differed. Controlling for the CPU model cut the spread (Table V). The Duet related-work passage cites 20-30% CPU differences between same-type instances with different CPU models, and about 15% between same-model instances, but these numbers are secondary and were not read at source.
- Steady versus fluctuating: the published data supports both. Leitner and Cito saw stable and unstable instances, and two identical instances with a fixed difference in mean IO. Duet's data show large run-to-run swings. A fixed offset is therefore consistent with a pod or host difference, but the fluctuation level, not the offset alone, decides whether it is systematic.
- Limit: these are cRSD values pooled over a whole configuration, not the difference between two specific machines. They bound the size of a typical gap, not the gap for one pair. Only a direct A/A test on Wikimedia (same build labelled as canary and baseline, if such traffic exists) or a per-host check would settle it.

Practical reading for the paper: a 6-8% steady offset can be called within normal instance-to-instance variability for JVM/memory-bound services, and should be called unusual for CPU-bound Go or C services on one instance type. The model should estimate a per-pair offset from early stages, not assume zero.

## Key quotes

- Leitner and Cito, Sec. 5.2.1: "in 63 of 82 configurations ... we experienced a cRSD of more than 5%." EC2 m3.large CPU 0.13; Java 7.22.
- Leitner and Cito, Sec. 5.2.2: "there are slow and fast, as well as stable and unstable instances ... the mean IO read/write speed of instance 9097 is almost twice as high as of instance 14704 ... there is no obvious trend in either of the time series."
- Leitner and Cito, Sec. 5.2.3: time of day and day of week: "unable to discover a clear impact."
- Duet, Fig. 1 caption: "the min-max range, which is about 16 % of the mean on the bare-metal server and about 150 % in the cloud."
- Duet, related work (secondary): same-type instance CPU variability "ranges between 10% and 20% and memory performance variability reaches as much as 270%."
- Uta et al., Sec. 3.1: bandwidth "varies between consecutive 10-second measurements up to 33% and 114%."

## Caveats

- All numbers come from 2014-2019 public clouds and older hardware. Current CPU fleets and runtimes may differ.
- Leitner and Cito's Table IV was read from a text-extracted layout; the Java and memory column assignments should be checked against the PDF (ACM TOIT p. A:10) before the paper quotes them.
- The steady-offset question needs the Wikimedia per-host or per-pod labels, which we do not have.

## Coordinator check (24 Nov)

Leitner and Cito's table was re-read from the arXiv PDF text (1411.2429).
CPU-bound spread for EC2 is 0.13 (m3.large), 0.21 (c3.large) and 0.12
(i2.xlarge). For m1.small it differs by region: 3.19 in one region and
12.81 in the other. Azure sizes are 17.8-19.1. So the 12.8% for m1.small
holds for one region only. Check the table caption for the exact statistic
(relative standard deviation in %) before quoting.

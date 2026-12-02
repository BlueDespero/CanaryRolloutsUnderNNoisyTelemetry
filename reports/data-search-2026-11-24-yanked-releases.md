# Data search 2026-11-24: yanked and deprecated releases in package registries

Question: how many software releases were withdrawn as bad, by a public count, to check the prior of about 5% bad releases (P(bad)) in the canary POMDP.

## Method

- Registries: PyPI JSON API (`pypi.org/pypi/<pkg>/json`, field `yanked` per file, PEP 592), crates.io versions API (`yanked` per version), npm registry (`deprecated` per version).
- Counting unit: a *version* (release). PyPI: a version counts as yanked when all of its files are yanked. Versions with no files are skipped. Pre-release versions (a, b, rc, dev, alpha, beta) are counted in the main figure and also shown without them.
- Packages: fixed before looking at results.
  - PyPI (50): boto3, botocore, urllib3, requests, certifi, idna, charset-normalizer, typing-extensions, setuptools, python-dateutil, s3transfer, six, packaging, numpy, pyyaml, cryptography, cffi, pycparser, pandas, pydantic, pydantic-core, annotated-types, rsa, pyasn1, google-api-core, protobuf, googleapis-common-protos, grpcio, colorama, platformdirs, filelock, virtualenv, fsspec, attrs, sqlalchemy, click, jinja2, markupsafe, importlib-metadata, zipp, pytz, tzdata, pyjwt, pluggy, pytest, wheel, jmespath, aiohttp, scipy, matplotlib. The public top-downloads list (hugovk.github.io) was blocked (CONNECT 403), so this hand-made list of well-known packages was used.
  - crates.io (50): the 50 most-downloaded crates, taken from `crates.io/api/v1/crates?sort=downloads&per_page=50` at run time (names are in the appendix).
  - npm (48): a hand-made list of popular unscoped packages (react, lodash, typescript, axios, express, webpack, eslint, jest, vue, ...). The list was planned as 50; only 48 were written, and this is stated here rather than corrected silently.
- Rate: 1 request per second, one User-Agent `canary-course-project-data-check`. No tokens, no sign-up. Scripts and raw JSON are in the scratchpad folder `yank/` (not committed).

## Counts and shares

| Registry | Packages | Releases (versions) | Yanked / deprecated | Pooled share | Median per-package share | Notes |
|---|---|---|---|---|---|---|
| PyPI, all versions | 50 | 10,369 | 89 | 0.86% | 1.25% | Excluding pre-releases: 80 of 9,788 = 0.82% (median 1.20%) |
| crates.io, all versions | 50 | 4,741 | 305 | 6.43% | 3.59% | Excluding pre-releases (versions with a "-" in the number): 295 of 4,533 = 6.51% (median 3.59%) |
| npm, all versions | 48 | 23,492 | 1,375 deprecated | 5.85% | 0.23% | Deprecation is a weaker signal. The mean per package (15%) is pulled up by a few packages with many deprecated versions |

## Reasons (where the registry gives one)

Only PyPI gives free-text yank reasons. crates.io gives no reason, and npm gives only the deprecated flag in this check.

PyPI, 89 yanked versions. The buckets come from a keyword classifier and are approximate; a reason can fit more than one bucket.

| Bucket | Count | Share of the 89 | Share of all 10,369 PyPI versions |
|---|---|---|---|
| Broken / bug-like (regression, segfault, deadlock, broken build, corrupt or missing files, truncation, outage) | 55 | 62% | 0.53% |
| Mistake / metadata / versioning (wrong Python support claim, wrong python_requires, wrong git commit, superseded RC, pre-release ordering, pinned dependency too low) | 21 | 24% | 0.20% |
| Security (CVE or advisory) | 3 | 3% | 0.03% |
| Other / link only / unclear (e.g. "License Violation", "Unintended change in behavior") | 3 | 3% | 0.03% |
| No reason given | 7 | 8% | 0.07% |

## Caveats

- Yanking is opt-in. Maintainers may not yank a broken release, and some yank for reasons that are not bugs. The rate is a lower bound on bad releases for PyPI and an upper-bound-ish mix for crates.io.
- Libraries are not services. A library release reaches users through dependency resolution and is not rolled out to a fraction of traffic. The yank is not a canary rollback decision.
- Patch and pre-release versions inflate the denominator. Some packages publish hundreds of versions (boto3 2,162, botocore 2,560, syn 363), so the pooled share is dominated by a few packages. The median per-package share is the better comparison.
- A yanked release is not known to have reached users, and a release yanked after a day is not the same as a bad rollout caught in minutes.
- Yank is a publisher action, so a release may be bad and never yanked (under-count), or yanked for cleanup (over-count).
- crates.io yanks are not reason-checked, so the 6.4% may include deliberate cleanups.

## Verdict

These public registry counts do not measure "bad release" directly, and they do not support a single number near 5% for that.

- PyPI, the one registry with reasons: all yanks are about 0.9% of versions (median package 1.3%). Only about 0.5% of versions are yanked for a broken-looking reason.
- crates.io: all yanks are about 6.4% pooled (median 3.6%), with no reasons available. This is the only registry near 5%, and it is the least specific measure.
- npm deprecation: about 6% pooled but a median of 0.2%. Deprecation is not "bad", so it is weak evidence.

Read together, the evidence spans roughly 0.5% (PyPI, broken reasons only) to 6% (crates, all yanks). A 5% prior is therefore within the plausible range only if every withdrawal counts as bad, which the reasons do not support for PyPI. The data suggest the prior should be checked at both about 1% and 5% in the sensitivity analysis. This is a recommendation for the student to decide, not a change to the prior.

## Per-package appendix

Generated from the raw JSON (scratchpad `yank/raw/`). Counts are versions (PyPI: versions with at least one file).

### PyPI

| Package | Versions | Yanked | Share |
|---|---|---|---|
| boto3 | 2161 | 0 | 0.00% |
| botocore | 2559 | 0 | 0.00% |
| urllib3 | 105 | 4 | 3.81% |
| requests | 160 | 2 | 1.25% |
| certifi | 79 | 1 | 1.27% |
| idna | 42 | 0 | 0.00% |
| charset-normalizer | 67 | 1 | 1.49% |
| typing-extensions | 52 | 0 | 0.00% |
| setuptools | 627 | 10 | 1.59% |
| python-dateutil | 28 | 0 | 0.00% |
| s3transfer | 64 | 1 | 1.56% |
| six | 29 | 0 | 0.00% |
| packaging | 55 | 1 | 1.82% |
| numpy | 139 | 1 | 0.72% |
| pyyaml | 32 | 1 | 3.12% |
| cryptography | 160 | 3 | 1.88% |
| cffi | 80 | 1 | 1.25% |
| pycparser | 27 | 0 | 0.00% |
| pandas | 121 | 1 | 0.83% |
| pydantic | 212 | 2 | 0.94% |
| pydantic-core | 165 | 3 | 1.82% |
| annotated-types | 9 | 0 | 0.00% |
| rsa | 36 | 2 | 5.56% |
| pyasn1 | 42 | 0 | 0.00% |
| google-api-core | 176 | 3 | 1.70% |
| protobuf | 224 | 5 | 2.23% |
| googleapis-common-protos | 87 | 1 | 1.15% |
| grpcio | 293 | 11 | 3.75% |
| colorama | 46 | 1 | 2.17% |
| platformdirs | 101 | 0 | 0.00% |
| filelock | 148 | 2 | 1.35% |
| virtualenv | 323 | 3 | 0.93% |
| fsspec | 102 | 3 | 2.94% |
| attrs | 36 | 1 | 2.78% |
| sqlalchemy | 344 | 3 | 0.87% |
| click | 66 | 1 | 1.52% |
| jinja2 | 52 | 0 | 0.00% |
| markupsafe | 36 | 0 | 0.00% |
| importlib-metadata | 134 | 2 | 1.49% |
| zipp | 66 | 0 | 0.00% |
| pytz | 126 | 0 | 0.00% |
| tzdata | 39 | 4 | 10.26% |
| pyjwt | 58 | 0 | 0.00% |
| pluggy | 25 | 1 | 4.00% |
| pytest | 193 | 1 | 0.52% |
| wheel | 84 | 3 | 3.57% |
| jmespath | 27 | 0 | 0.00% |
| aiohttp | 314 | 7 | 2.23% |
| scipy | 103 | 2 | 1.94% |
| matplotlib | 115 | 1 | 0.87% |

### crates.io

| Crate | Versions | Yanked | Share |
|---|---|---|---|
| hashbrown | 57 | 4 | 7.02% |
| syn | 363 | 17 | 4.68% |
| getrandom | 48 | 2 | 4.17% |
| bitflags | 64 | 7 | 10.94% |
| rand_core | 42 | 4 | 9.52% |
| rand | 95 | 2 | 2.11% |
| base64 | 45 | 0 | 0.00% |
| libc | 209 | 9 | 4.31% |
| quote | 95 | 0 | 0.00% |
| proc-macro2 | 163 | 2 | 1.23% |
| windows-sys | 23 | 2 | 8.70% |
| indexmap | 57 | 1 | 1.75% |
| thiserror-impl | 91 | 0 | 0.00% |
| thiserror | 92 | 0 | 0.00% |
| itertools | 131 | 0 | 0.00% |
| cfg-if | 17 | 1 | 5.88% |
| memchr | 47 | 1 | 2.13% |
| unicode-ident | 29 | 2 | 6.90% |
| serde | 316 | 3 | 0.95% |
| regex-syntax | 80 | 1 | 1.25% |
| rand_chacha | 16 | 0 | 0.00% |
| itoa | 38 | 0 | 0.00% |
| serde_derive | 271 | 1 | 0.37% |
| serde_json | 186 | 2 | 1.08% |
| heck | 11 | 0 | 0.00% |
| autocfg | 18 | 1 | 5.56% |
| log | 65 | 6 | 9.23% |
| once_cell | 67 | 8 | 11.94% |
| cc | 234 | 2 | 0.85% |
| regex-automata | 43 | 1 | 2.33% |
| socket2 | 59 | 19 | 32.20% |
| smallvec | 90 | 20 | 22.22% |
| rustix | 171 | 9 | 5.26% |
| digest | 69 | 29 | 42.03% |
| regex | 170 | 4 | 2.35% |
| aho-corasick | 63 | 2 | 3.17% |
| block-buffer | 41 | 4 | 9.76% |
| ryu | 35 | 0 | 0.00% |
| clap | 464 | 92 | 19.83% |
| linux-raw-sys | 107 | 5 | 4.67% |
| cpufeatures | 27 | 6 | 22.22% |
| parking_lot_core | 54 | 3 | 5.56% |
| windows_x86_64_msvc | 38 | 1 | 2.63% |
| bytes | 60 | 4 | 6.67% |
| parking_lot | 59 | 1 | 1.69% |
| strsim | 25 | 1 | 4.00% |
| mio | 82 | 8 | 9.76% |
| pin-project-lite | 32 | 17 | 53.12% |
| http | 45 | 0 | 0.00% |
| windows_x86_64_gnu | 37 | 1 | 2.70% |

### npm

| Package | Versions | Deprecated | Share |
|---|---|---|---|
| react | 3019 | 2 | 0.07% |
| react-dom | 2974 | 12 | 0.40% |
| lodash | 117 | 1 | 0.85% |
| typescript | 3894 | 0 | 0.00% |
| axios | 148 | 52 | 35.14% |
| chalk | 45 | 2 | 4.44% |
| debug | 77 | 17 | 22.08% |
| semver | 122 | 0 | 0.00% |
| tslib | 47 | 1 | 2.13% |
| commander | 125 | 0 | 0.00% |
| ms | 32 | 0 | 0.00% |
| uuid | 56 | 38 | 67.86% |
| glob | 176 | 160 | 90.91% |
| minimist | 31 | 0 | 0.00% |
| yargs | 267 | 0 | 0.00% |
| express | 290 | 173 | 59.66% |
| webpack | 893 | 0 | 0.00% |
| rxjs | 168 | 3 | 1.79% |
| moment | 77 | 2 | 2.60% |
| eslint | 434 | 405 | 93.32% |
| prettier | 201 | 1 | 0.50% |
| jest | 383 | 0 | 0.00% |
| vue | 604 | 125 | 20.70% |
| next | 4047 | 144 | 3.56% |
| undici | 319 | 0 | 0.00% |
| inherits | 7 | 0 | 0.00% |
| js-yaml | 93 | 0 | 0.00% |
| qs | 158 | 15 | 9.49% |
| mkdirp | 42 | 25 | 59.52% |
| rimraf | 87 | 66 | 75.86% |
| fs-extra | 105 | 0 | 0.00% |
| dotenv | 115 | 0 | 0.00% |
| mime | 59 | 1 | 1.69% |
| async | 93 | 1 | 1.08% |
| bluebird | 223 | 4 | 1.79% |
| underscore | 55 | 1 | 1.82% |
| jquery | 66 | 50 | 75.76% |
| zod | 1013 | 0 | 0.00% |
| supertest | 80 | 74 | 92.50% |
| vite | 770 | 0 | 0.00% |
| esbuild | 482 | 0 | 0.00% |
| rollup | 980 | 0 | 0.00% |
| nodemon | 263 | 0 | 0.00% |
| cross-spawn | 58 | 0 | 0.00% |
| which | 37 | 0 | 0.00% |
| readable-stream | 106 | 0 | 0.00% |
| string-width | 32 | 0 | 0.00% |
| strip-ansi | 22 | 0 | 0.00% |

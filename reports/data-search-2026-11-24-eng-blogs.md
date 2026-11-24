# Data search, 24 Nov 2026: company engineering blogs

Goal: published canary numbers (false positives, misses, healthy offsets, stage durations, rollback rates).

## Host reachability (curl to https://HOST/, 15 s timeout, 1 s apart)

| Host | Result |
|---|---|
| netflixtechblog.com | CONNECT tunnel failed, 403 (blocked by network policy) |
| eng.uber.com | CONNECT tunnel failed, 403 (blocked by network policy) |
| www.uber.com/blog | CONNECT tunnel failed, 403 (blocked by network policy) |
| engineering.linkedin.com | CONNECT tunnel failed, 403 (blocked by network policy) |
| slack.engineering | CONNECT tunnel failed, 403 (blocked by network policy) |
| shopify.engineering | CONNECT tunnel failed, 403 (blocked by network policy) |
| www.etsy.com/codeascraft | CONNECT tunnel failed, 403 (blocked by network policy) |
| engineering.fb.com | CONNECT tunnel failed, 403 (blocked by network policy) |
| dropbox.tech | CONNECT tunnel failed, 403 (blocked by network policy) |
| stripe.com/blog | CONNECT tunnel failed, 403 (blocked by network policy) |
| blog.cloudflare.com | CONNECT tunnel failed, 403 (blocked by network policy) |
| github.blog | CONNECT tunnel failed, 403 (blocked by network policy) |
| about.gitlab.com/blog | CONNECT tunnel failed, 403 (blocked by network policy) |
| engineering.atspotify.com | CONNECT tunnel failed, 403 (blocked by network policy) |
| medium.com | CONNECT tunnel failed, 403 (blocked by network policy) |
| discord.com/blog | CONNECT tunnel failed, 403 (blocked by network policy) |
| booking.ai | CONNECT tunnel failed, 403 (blocked by network policy) |
| engineering.zalando.com | CONNECT tunnel failed, 403 (blocked by network policy) |
| monzo.com/blog | CONNECT tunnel failed, 403 (blocked by network policy) |
| segment.com/blog | CONNECT tunnel failed, 403 (blocked by network policy) |

Control check: https://example.com/ also returned CONNECT 403, so the proxy allows only an allowlist and none of these blog hosts is on it. No workaround was attempted.

## Useful posts with numbers

None. No blog could be fetched, so no quote, number or date was read. Numbers recalled from memory are not recorded here because they could not be verified.

## Verdict

Dead end from this session (all 20 hosts blocked). Earlier rounds (log rows of 17 and 24 Nov) already found that Netflix, Spotify, Meta, Uber and Airbnb publish no canary false-positive rate or healthy-offset figure in the papers and snippets seen. To retry, the user would need to approve these hosts in the network policy (github.blog and netflixtechblog.com are the likeliest to hold rollback or canary figures); see data-search-blocked-hosts.md.

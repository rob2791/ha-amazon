# Security hardening (personal fork)

This branch reduces several identified risks without changing Amazon's
unofficial device authorization flow. It is not a security certification.

- Validate the exact Amazon callback origin and path and reject duplicate codes.
- Reject unknown storefronts before constructing credential-bearing URLs.
- Never follow redirects for token, device registration, cookie exchange,
  live-map POSTs or photos; page GETs may follow at most five HTTPS redirects
  within the selected www storefront only.
- Restrict delivery-photo downloads to the exact S3 hostname represented by
  the upstream fixture, not arbitrary S3 buckets. Reject redirects, unexpected
  image types and bodies exceeding 10 MiB even with no Content-Length.
  No live storefront photo hostname or response MIME type has been verified.
  Upstream issue [#63](https://github.com/ha-parcel-integrations/ha-amazon/issues/63)
  confirms US photos worked upstream, but the actual URLs were shared privately.
  US (and other storefronts') photos may stop working in this fork. Never add a
  blanket AWS wildcard. JPEG, PNG and WebP are accepted; generic octet-stream
  responses are accepted only when their bounded body starts with a matching
  raster signature. Other formats or MIME types remain blocked.
- Force imported website cookies to be Secure and HttpOnly and reject unrelated
  cookie domains. Keep token values out of registration reprs and sensitive
  network exception strings out of normal coordinator logs.
- Keep only parsed delivery fields from embedded page state; persist only the
  status fields needed after parsing. Historic backups and recorder history
  can still contain data from earlier versions.
- Carrier hand-off is now off by default for new entries; existing opt-in
  settings remain unchanged. A version 1.1 to 1.2 config-entry migration saves
  the previous implicit True for entries missing that option, without changing
  explicit opt-outs or other options. New entries use the unticked default.
  Live tracking and history remain opt-in.

## Remaining risks and installation gate

The integration still uses Amazon's persistent refresh token to mint signed-in
website cookies. Amazon does not provide a tracking-only scope here. Home
Assistant persists the refresh token in its normal configuration storage;
application-level encryption with a key stored on the same HA instance would
not prevent another component in the same process from reading it. Protect
configuration, backups and administrator access. Do not share a landing URL,
token, cookie, or signed photo URL in a public issue or repository.

Custom integrations execute in Home Assistant Core: a fork is not a sandbox.
Outbound checks are defense in depth, not a firewall or protection from
malicious code running in the same process. Order contents and addresses may
still appear in HA entities and caches. Restrict recorder/remote access as needed.

Before installation, review the complete diff, run the Home Assistant test suite,
and validate an active US delivery. Live GPS availability in the US remains
unverified; unknown photo hosts and cross-storefront redirects fail closed.
Pin a reviewed commit or release, disable automatic upstream updates, and
review upstream changes before merging. The inherited release/validation
workflows reference upstream shared workflows: keep automatic release disabled
on the personal fork or review and pin those workflows before enabling them.

No real Amazon account credentials are needed for the tests. The follow-up review
verified the shared global sign-in callback, storefront domain tuple, retained
status fields and the poll rescheduling wrapper in source. Regression tests cover
these and the migration; full pytest execution remains outstanding.


## Isolated CI

The shared validation workflow at upstream commit
`9f784852eb6cc3adcc6277a313b98c68ae3cc80c` delegates to mutable actions and
checks out suite scripts without a ref. Instead of enabling it, this fork has
its own `Security test suite` workflow, with official GitHub checkout and
setup-python actions pinned to full commit SHAs, read-only contents permission,
no secrets, no persisted Git credentials, no dependency cache, and a separate
name that does not trigger the inherited Release workflow. It runs the same
complete pytest suite and 95% coverage gate on a temporary runner; it does not
run the upstream HACS, hassfest, lint, mypy or suite policy jobs. Python patch
versions and packages resolved from the existing requirements-dev.txt are not
fully locked; the workflow logs resolved versions for review. Do not enter
Amazon credentials into GitHub Actions. Keep the inherited release and
validation workflows disabled.

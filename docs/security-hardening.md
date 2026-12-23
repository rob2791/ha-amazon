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
  Other legitimate photo hosts, including US hosts, may be rejected until
  independently verified and explicitly added. Never add a blanket AWS wildcard.
- Force imported website cookies to be Secure and HttpOnly and reject unrelated
  cookie domains. Keep token values out of registration reprs and sensitive
  network exception strings out of normal coordinator logs.
- Keep only parsed delivery fields from embedded page state; persist only the
  status fields needed after parsing. Historic backups and recorder history
  can still contain data from earlier versions.
- Carrier hand-off is now off by default for new entries; existing opt-in
  settings remain unchanged. Live tracking and history remain opt-in.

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

No real Amazon account credentials are needed for the synthetic tests.

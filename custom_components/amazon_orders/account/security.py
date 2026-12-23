"""Fail-closed URL and response limits for the Amazon integration."""

from urllib.parse import urljoin, urlsplit

from ..const import COUNTRY_DOMAINS
from .errors import AmazonApiError

# Only the upstream fixture-backed delivery-photo endpoint is allowed.
# Real storefront hostnames remain unverified, including the US.
# Do not allow *.amazonaws.com: those hosts can be controlled by anyone.
PHOTO_HOSTS = frozenset({"gb-prod-temp.s3.eu-west-1.amazonaws.com"})
MAX_PHOTO_BYTES = 10 * 1024 * 1024
MAX_PAGE_REDIRECTS = 5
REDIRECT_STATUSES = frozenset({301, 302, 303, 307, 308})


def validate_domain(domain: str) -> None:
    """Reject unknown storefronts before constructing credential-bearing URLs."""
    if domain not in COUNTRY_DOMAINS:
        raise AmazonApiError("unsupported Amazon storefront")


def _checked_https(url: str, hosts: frozenset[str]) -> str:
    """Require an exact HTTPS host, no credentials, and the standard port."""
    try:
        if any(ord(char) < 32 or ord(char) == 127 or char == "\\" for char in url):
            raise ValueError
        parts = urlsplit(url)
        if (
            parts.scheme != "https"
            or parts.hostname not in hosts
            or parts.netloc.lower() not in (parts.hostname, f"{parts.hostname}:443")
            or parts.username is not None
            or parts.password is not None
            or parts.port not in (None, 443)
        ):
            raise ValueError
    except ValueError:
        # Never include a possibly signed URL or credential in an error.
        raise AmazonApiError("blocked untrusted request destination") from None
    return url


def storefront_url(domain: str, path: str, *, base: str | None = None) -> str:
    """Resolve a relative link or redirect only within the selected storefront."""
    validate_domain(domain)
    return _checked_https(
        urljoin(base or f"https://www.{domain}/", path),
        frozenset({f"www.{domain}"}),
    )


def photo_url(url: str) -> str:
    """Allow only a reviewed photo host; no arbitrary S3 buckets."""
    return _checked_https(url, PHOTO_HOSTS)

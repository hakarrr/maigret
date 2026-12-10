"""A retried site is checked on a mirror; the swap must not outlive that check."""

from types import SimpleNamespace
from unittest.mock import Mock

from maigret.checking import make_site_result


def _site():
    return SimpleNamespace(
        name="mirrored",
        url="{urlMain}/{username}",
        url_main="https://main.example",
        url_subpath=None,
        url_probe=None,
        headers={},
        mirrors=["https://mirror.example"],
        protection=[],
        protocol="https",
        disabled=False,
        type="username",
        regex_check=None,
        get_params=None,
        request_method=None,
        request_payload=None,
        check_type="status_code",
        request_head_only=False,
        encoding=None,
    )


def _options():
    return {
        "parsing": False,
        "cookie_jar": None,
        "curl_cookie_jar": None,
        "forced": False,
        "cloudflare_bypass": None,
        "proxy": None,
        "checkers": {"https": Mock()},
        "timeout": 5,
        "id_type": "username",
    }


def test_retried_check_may_use_a_mirror():
    site = _site()
    result = make_site_result(site, "someone", _options(), Mock(), retry=1)
    assert result["url_user"] == "https://mirror.example/someone"


def test_retry_mirror_does_not_change_the_site_for_later_usernames():
    """The site object is shared by every username in the run. A retry that
    replaced its url_main in place left the mirror behind for usernames whose
    own check never failed, so their URL depended on someone else's retry."""
    site = _site()
    make_site_result(site, "failed-one", _options(), Mock(), retry=1)

    result = make_site_result(site, "other-one", _options(), Mock())

    assert site.url_main == "https://main.example"
    assert result["url_user"] == "https://main.example/other-one"

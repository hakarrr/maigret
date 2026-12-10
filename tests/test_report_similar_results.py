"""Reports must not present a similar-name guess as a detected account.

A site checked under a lookalike username comes back CLAIMED with
``is_similar`` set, and the terminal marks it ``[?]``. The HTML, PDF, Markdown
and graph reports already leave those out. The TXT report counted them in
"Total Websites Username Detected On" and the CSV report had no column saying
which rows were guesses.
"""

import io

import pytest

from maigret.report import generate_txt_report
from maigret.result import MaigretCheckResult, MaigretCheckStatus
from maigret.sites import MaigretSite


def _result(status, ids=None, url='https://site.example/alice'):
    return MaigretCheckResult(
        username='alice',
        site_name='Site',
        site_url_user=url,
        status=status,
        query_time=1.0,
        context=None,
        ids_data=ids or {},
        tags=[],
    )


def _site_entry(status, is_similar=False, url_user='https://site.example/alice'):
    return {
        'username': 'alice',
        'parsing_enabled': True,
        'url_main': 'https://site.example/',
        'url_user': url_user,
        'status': _result(status, url=url_user),
        'http_status': 200,
        'is_similar': is_similar,
        'rank': 1,
        'site': MaigretSite('Site', {}),
        'found': True,
        'ids_data': {},
    }


def _results():
    return {
        'ConfirmedSite': _site_entry(MaigretCheckStatus.CLAIMED),
        'LookalikeSite': _site_entry(
            MaigretCheckStatus.CLAIMED,
            is_similar=True,
            url_user='https://lookalike.example/alice2',
        ),
        'FreeSite': _site_entry(MaigretCheckStatus.AVAILABLE, url_user=''),
        # a claimed result the site returned without a profile link
        'NoUrlSite': _site_entry(MaigretCheckStatus.CLAIMED, url_user=''),
    }


def _txt_report():
    out = io.StringIO()
    generate_txt_report('alice', _results(), out)
    return out.getvalue()


def test_txt_report_skips_a_similar_name_guess():
    report = _txt_report()

    assert 'https://site.example/alice' in report
    assert 'lookalike.example' not in report


def test_txt_report_total_counts_only_confirmed_accounts():
    report = _txt_report()

    assert report.strip().endswith('Total Websites Username Detected On : 1')


def test_txt_report_writes_no_empty_line_for_a_detected_account_without_url():
    report = _txt_report()

    assert '' not in report.splitlines()


def test_txt_report_with_only_a_guess_reports_nothing_detected():
    results = {
        'LookalikeSite': _site_entry(
            MaigretCheckStatus.CLAIMED,
            is_similar=True,
            url_user='https://lookalike.example/alice2',
        ),
    }
    out = io.StringIO()
    generate_txt_report('alice', results, out)

    assert out.getvalue() == 'Total Websites Username Detected On : 0'

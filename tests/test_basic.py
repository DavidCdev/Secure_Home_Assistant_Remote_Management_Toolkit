import pytest
from sha_rmt import __version__
from sha_rmt.audit import record


def test_version():
    assert __version__ is not None


def test_audit_record():
    e = record('test_action', actor='pytest', details={'ok': True})
    assert e['action'] == 'test_action'
    assert e['actor'] == 'pytest'


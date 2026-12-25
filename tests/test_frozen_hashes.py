"""Every frozen rule stores the sha256 prefix of its code; a change to a hashed file breaks the forward test."""
import glob, hashlib, json, os
import pytest
from conftest import ML

FROZEN = [j for j in sorted(glob.glob(os.path.join(ML, "results", "frozen_*.json"))) if isinstance(json.load(open(j)).get("code_sha"), dict)]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def resolve(name):
    for p in (os.path.join(ML, name), os.path.join(ML, "results", name)):
        if os.path.exists(p): return p
    return None


def test_there_are_six_frozen_rules_with_hashes():
    assert len(FROZEN) == 6


@pytest.mark.parametrize("jfile", FROZEN, ids=os.path.basename)
def test_frozen_code_unchanged(jfile):
    code = json.load(open(jfile))["code_sha"]
    for name, h in code.items():
        p = resolve(name)
        assert p is not None, f"{name} missing"
        assert sha(p).startswith(h), f"{name} changed since the freeze recorded in {os.path.basename(jfile)}"

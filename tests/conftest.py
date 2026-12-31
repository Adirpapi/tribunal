import pytest

from app.models import FakeClient
from app.trial import ROLES, Panel, load_prompts, run_trial

CHARGE = "Fake charge sheet for tests."


@pytest.fixture
def prompts():
    return load_prompts()


@pytest.fixture
def panel():
    return Panel({r: "test/model" for r in ROLES}, 500, 10.0)


@pytest.fixture
def run(prompts, panel):
    def _run(client=None, panel_=None):
        client = client or FakeClient()
        return client, run_trial(client, CHARGE, prompts, panel_ or panel)
    return _run

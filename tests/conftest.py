import pytest

import i18n


@pytest.fixture(autouse=True)
def english_by_default():
    """App tests switch the interface language; pure-function tests expect English."""
    i18n.LANG = "en"
    yield
    i18n.LANG = "en"

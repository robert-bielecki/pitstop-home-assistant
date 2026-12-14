"""The card file is loaded as `.../pitstop-card.js?v=<CARD_VERSION>`. If the card changes and this number does not, a browser keeps the old file
(that is how "Custom element doesn't exist" happens after an update). It must always be the integration's own version."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).parent.parent / "custom_components" / "pitstop"


def test_card_version_follows_the_integration_version():
    manifest = json.loads((ROOT / "manifest.json").read_text())["version"]
    card = re.search(r'^CARD_VERSION = "([^"]+)"', (ROOT / "const.py").read_text(), re.M).group(1)
    assert card == manifest

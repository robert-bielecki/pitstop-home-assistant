"""Test setup: `custom_components.pitstop` is importable from the repository root.

Two kinds of tests live here and cannot share one run, because Home Assistant's pytest plugin blocks real sockets and takes over the event loop:
  - tests/test_config_flow.py runs on a real Home Assistant (plugin on):
      uv run --python 3.13 --with pytest-homeassistant-custom-component --with home-assistant-frontend pytest tests/test_config_flow.py -o asyncio_mode=auto
  - the rest (test_api.py, test_services.py) run with plain pytest and Home Assistant, but without the test kit:
      uv run --python 3.13 --with homeassistant --with pytest --with pytest-asyncio --with aiohttp pytest tests/test_api.py tests/test_services.py -o asyncio_mode=auto
  - the card logic: node tests/card-add.test.mjs
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

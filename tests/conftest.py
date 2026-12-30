"""Gemeinsame Fixtures: das Handbeispiel mit vier Lieferungen je Gruppe (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def mini():
    """(Punktwerte, fehlerhaft). Gruppe A hat Spielraum 2 (0,5 je Punkt), B Spielraum 1 (1 je Punkt). Verpasst kostet 3, unnötig geprüft 1."""
    return [3.0, 4.0, 5.0, 6.0], [False, False, True, True]

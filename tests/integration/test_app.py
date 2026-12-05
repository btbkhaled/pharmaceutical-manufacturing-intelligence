from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    "page",
    ["app/Home.py", "app/pages/1_Data_Provenance.py", "app/pages/2_Formulation_Explorer.py"],
)
def test_pages_render(page: str) -> None:
    at = AppTest.from_file(str(ROOT / page), default_timeout=40).run()
    assert not at.exception, at.exception

"""Run the Streamlit page headlessly and interact with it (no browser needed)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


@pytest.fixture
def app():
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    return at


def test_page_renders(app):
    assert app.title[0].value == "Accor reservations dashboard"
    assert len(app.metric) == 6
    assert app.metric[1].value == "179,107"


def test_continent_filter_narrows_countries(app):
    app.multiselect(key="filter_continent").select("Asia").run()
    assert not app.exception
    countries = app.multiselect(key="filter_country").options
    assert "United Arab Emirates" in countries and "France" not in countries


def test_empty_selection_shows_message(app):
    app.session_state["filter_brand"] = []
    app.run()
    assert not app.exception
    assert "No reservations" in app.info[0].value


def test_reset_restores_defaults(app):
    app.multiselect(key="filter_channel").select("Phone").run()
    assert app.metric[1].value != "179,107"
    app.button[0].click().run()
    assert app.metric[1].value == "179,107"
    assert app.session_state["filter_channel"] == []


def test_mix_dimension_switch(app):
    app.selectbox(key="mix_dimension").select("room_type").run()
    assert not app.exception

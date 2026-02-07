"""Tests for configuration management."""
import pytest
import json
import os
from pathlib import Path
from ha_cli.config import Config


@pytest.fixture
def temp_config_dir(tmp_path):
    config_dir = tmp_path / ".ha-cli"
    config_dir.mkdir()
    return config_dir


@pytest.fixture
def config(temp_config_dir, monkeypatch):
    monkeypatch.setattr(Path, 'home', lambda: temp_config_dir.parent)
    return Config()


def test_save_and_load_config(config):
    url = "http://homeassistant.local:8123"
    token = "test-token-12345"
    config.save(url, token)
    loaded = config.load()
    assert loaded is not None
    assert loaded['url'] == url
    assert loaded['token'] == token

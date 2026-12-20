import json

import pytest

from notary_migration.live_config import LiveConfig


def example_config():
    return {
        "allowed_origin": "https://example.test",
        "selectors": {
            "document_rows": ".row",
            "document_id": ".id",
            "open_document": ".open",
            "party_groups": ".group",
            "group_role_attribute": "data-role",
            "person_rows": ".person",
            "person_key_attribute": "data-key",
            "selected_person": ".person.selected",
            "selected_person_key_attribute": "data-key",
            "mobile": ".mobile",
            "mobile_owner_attribute": "data-person-key",
            "back_to_list": ".back",
        },
        "page_marker": ".page-number",
        "next_page": ".next",
        "challenge": ".captcha",
        "loading_indicator": ".loading-overlay",
        "max_pages": 2,
        "delay_seconds": 1.5,
    }


def load(tmp_path, data):
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return LiveConfig.from_file(path)


def test_config_is_explicit_and_host_is_exact(tmp_path):
    cfg = load(tmp_path, example_config())
    cfg.assert_page_allowed("https://example.test/list?page=1")
    for url in [
        "https://evil.example.test/list",
        "http://example.test/list",
        "https://example.test.evil.org/list",
        "about:blank",
    ]:
        with pytest.raises(RuntimeError, match="authorized HTTPS origin"):
            cfg.assert_page_allowed(url)


@pytest.mark.parametrize(
    "field,value",
    [
        ("allowed_origin", "http://example.test"),
        ("allowed_origin", "https://example.test/path"),
        ("allowed_origin", "https://user:pass@example.test"),
        ("max_pages", 0),
        ("max_pages", True),
        ("delay_seconds", 0),
        ("delay_seconds", -1),
        ("challenge", ""),
    ],
)
def test_invalid_config_rejected(tmp_path, field, value):
    data = example_config()
    data[field] = value
    with pytest.raises(ValueError):
        load(tmp_path, data)


def test_missing_selector_fails(tmp_path):
    data = example_config()
    del data["selectors"]["mobile"]
    with pytest.raises(TypeError):
        load(tmp_path, data)



def test_combined_grid_configuration_and_adapter_factory(tmp_path):
    from notary_migration.grid_adapter import GridSelectors
    from notary_migration.live_adapter import (
        GuardedCombinedGridAdapter,
        build_guarded_adapter,
    )

    data = example_config()
    data["adapter_mode"] = "combined_grid"
    data["selectors"] = {
        "document_rows": ".doc",
        "document_id": ".docid",
        "open_document": ".open",
        "person_rows": ".person",
        "person_identity": ".identity",
        "person_role": ".role",
        "selected_identity": "#selected",
        "mobile_field": "#mobile",
        "mobile_owner_attribute": "data-owner",
        "back_to_list": "#back",
    }
    cfg = load(tmp_path, data)
    assert isinstance(cfg.selectors, GridSelectors)
    assert cfg.adapter_mode == "combined_grid"
    adapter = build_guarded_adapter(None, cfg)
    assert isinstance(adapter, GuardedCombinedGridAdapter)


def test_wrong_grid_config_rejected(tmp_path):
    data = example_config()
    data["adapter_mode"] = "combined_grid"
    with pytest.raises(TypeError):
        load(tmp_path, data)


def test_unknown_adapter_mode_rejected(tmp_path):
    data = example_config()
    data["adapter_mode"] = "magic"
    with pytest.raises(ValueError, match="adapter_mode"):
        load(tmp_path, data)

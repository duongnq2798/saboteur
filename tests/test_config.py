import pytest

from saboteur.config import DEFAULT_TOML, Config, ExecuteSection, load_config


def test_defaults_match_spec(tmp_path):
    cfg = load_config(tmp_path)
    assert cfg.saboteur.time_budget_s == 300
    assert cfg.saboteur.max_rounds == 2
    assert cfg.llm.model == "auto"
    assert cfg.llm.max_calls == 60
    assert cfg.llm.prove_reserve == 0.4
    assert cfg.llm.concurrency == 8
    assert cfg.prove.max_survivors == 6
    assert cfg.prove.attempts == 2
    assert cfg.verdict.block_on_inert_tests == "auto"
    assert cfg.verdict.block_on_proven_gaps == 1


def test_default_toml_round_trips(tmp_path):
    (tmp_path / "saboteur.toml").write_text(DEFAULT_TOML, encoding="utf-8")
    assert load_config(tmp_path) == Config()


def test_partial_toml_overrides_one_value(tmp_path):
    (tmp_path / "saboteur.toml").write_text("[llm]\nmax_calls = 10\n", encoding="utf-8")
    cfg = load_config(tmp_path)
    assert cfg.llm.max_calls == 10
    assert cfg.llm.model == "auto"


def test_unknown_key_is_rejected(tmp_path):
    (tmp_path / "saboteur.toml").write_text("[llm]\nmax_cals = 10\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(tmp_path)


def test_workers_auto_is_at_least_one():
    assert ExecuteSection().resolved_workers() >= 1
    assert ExecuteSection(workers=3).resolved_workers() == 3

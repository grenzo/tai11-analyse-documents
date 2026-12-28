"""Configuration des fournisseurs (F21) : fichier livré, validations, aucun secret."""

from __future__ import annotations

import re
from importlib import resources
from pathlib import Path

import pytest

from tai_llm import Api, ConfigError, LLMClient, ProviderConfig, load_config


def test_packaged_configuration_is_valid_and_free_by_default() -> None:
    config = load_config(env={})
    assert config.daily_budget_usd == 0
    assert {
        "groq-gpt-oss-20b",
        "groq-gpt-oss-120b",
        "mistral-small",
        "local-qwen3-4b",
    } <= config.models.keys()
    for key in config.models:
        model, provider = config.resolve(key)
        assert provider.daily_budget_usd == 0
        assert model.price_in_per_mtok == model.price_out_per_mtok == 0, key
        if provider.external:
            assert provider.base_url.startswith("https://"), key
            assert provider.api_key_env, key
    assert config.providers["local"].external is False


def test_packaged_configuration_contains_no_secret() -> None:
    text = resources.files("tai_llm").joinpath("models.toml").read_text(encoding="utf-8")
    assert not re.search(r"\b(sk-|gsk_|AIza|sk-ant-)\w+", text)
    assert "api_key =" not in text


def test_configuration_file_from_the_environment(tmp_path: Path) -> None:
    path = tmp_path / "llm.toml"
    path.write_text(
        '[providers.p]\nbase_url = "https://x.example.test/v1"\n'
        '[models.a]\nprovider = "p"\nmodel = "a-1"\nprice_in_per_mtok = 0\nprice_out_per_mtok = 0\n',
        encoding="utf-8",
    )
    config = load_config(env={"TAI_LLM_CONFIG": str(path)})
    assert list(config.models) == ["a"]


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("pas du toml = = =", "invalide"),
        ('[providers.p]\nbase_url = "http://x.example.test"\n[models]', "en clair refusé"),
        ('[providers.p]\nbase_url = "https://u:p@x.example.test"\n[models]', "identifiants"),
        ('[providers.p]\nbase_url = "https://x.example.test/?key=1"\n[models]', "paramètres"),
        ('[providers.p]\nbase_url = "ftp://x.example.test"\n[models]', "URL de fournisseur invalide"),
        ('[providers.p]\nbase_url = "https://x.example.test"\napi_key_env = "ma clé"\n[models]', "variable"),
        (
            '[providers]\n[models.a]\nprovider = "absent"\nmodel = "a"\nprice_in_per_mtok = 0\nprice_out_per_mtok = 0',
            "fournisseur inconnu",
        ),
        (
            '[providers.p]\nbase_url = "https://x.example.test"\n[models.a]\nprovider = "p"\nmodel = "a"',
            "price_in",
        ),
        ('[providers.p]\nbase_url = "https://x.example.test"\napi_key = "sk-1"\n[models]', "api_key"),
    ],
)
def test_invalid_configurations_are_refused(tmp_path: Path, content: str, message: str) -> None:
    path = tmp_path / "llm.toml"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ConfigError, match=message):
        load_config(path)


def test_missing_configuration_file_is_a_config_error(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match=r"absent\.toml"):
        load_config(tmp_path / "absent.toml")


def test_local_provider_may_use_plain_http_and_an_environment_url() -> None:
    provider = ProviderConfig(base_url="http://localhost:11434/v1/", base_url_env="LOCAL_URL", external=False)
    assert provider.resolved_base_url({}) == "http://localhost:11434/v1"
    assert provider.resolved_base_url({"LOCAL_URL": "http://host.docker.internal:11434/v1"}) == (
        "http://host.docker.internal:11434/v1"
    )
    external = ProviderConfig(base_url="https://x.example.test", base_url_env="URL", api=Api.OPENAI)
    with pytest.raises(ConfigError, match="en clair"):
        external.resolved_base_url({"URL": "http://x.example.test"})


def test_unknown_model_lists_the_configured_ones() -> None:
    with pytest.raises(ConfigError, match="groq-gpt-oss-20b"):
        load_config(env={}).resolve("gpt-inexistant")


def test_client_from_environment_uses_the_state_directory(tmp_path: Path) -> None:
    client = LLMClient.from_env({"TAI_LLM_STATE_DIR": str(tmp_path / "etat")})
    assert client.cache is not None
    assert client.ledger.path == tmp_path / "etat" / "usage.sqlite3"
    without_cache = LLMClient.from_env({"TAI_LLM_STATE_DIR": str(tmp_path), "TAI_LLM_CACHE": "off"})
    assert without_cache.cache is None


@pytest.mark.parametrize(
    ("url", "key", "accepted"),
    [
        ("http://localhost:11434/v1", True, True),
        ("http://host.docker.internal:11434/v1", True, True),
        ("http://ollama:11434/v1", True, True),  # service Compose
        ("http://192.168.1.20:11434/v1", False, True),  # réseau privé, sans clé
        ("http://192.168.1.20:11434/v1", True, False),  # clé en clair sur le réseau
        ("http://gpu.dept.example.test/v1", False, False),  # hôte nommé distant : https
        ("https://gpu.dept.example.test/v1", True, True),
        ("http://localhost:11434/v1\n", False, False),
    ],
)
def test_plain_http_is_limited_to_the_machine_or_a_private_network(
    url: str, key: bool, accepted: bool
) -> None:
    def build() -> ProviderConfig:
        return ProviderConfig(base_url=url, external=False, api_key_env="LOCAL_KEY" if key else None)

    if accepted:
        build()
    else:
        with pytest.raises(ValueError, match=r"https|caractère"):
            build()


def test_reserved_request_fields_cannot_come_from_extra_body(tmp_path: Path) -> None:
    path = tmp_path / "llm.toml"
    path.write_text(
        '[providers.p]\nbase_url = "https://x.example.test"\n[models.a]\nprovider = "p"\nmodel = "a"\n'
        "price_in_per_mtok = 0\nprice_out_per_mtok = 0\nextra_body = { max_completion_tokens = 100000 }\n",
        encoding="utf-8",
    )
    with pytest.raises(ConfigError, match="max_completion_tokens"):
        load_config(path)


def test_wait_limit_from_the_environment() -> None:
    assert load_config(env={}).max_wait_s == 30
    assert load_config(env={"TAI_LLM_MAX_WAIT_S": "300"}).max_wait_s == 300
    with pytest.raises(ConfigError):
        load_config(env={"TAI_LLM_MAX_WAIT_S": "9999"})

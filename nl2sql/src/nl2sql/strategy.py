"""Stratégies S0 à S6 (F13, F14) : un fichier YAML versionné par stratégie, haché dans `meta`.

Le hachage porte sur la stratégie normalisée (et non sur le texte du fichier) : un
commentaire ne le change pas, une variante d'ablation (`without`) en a un autre.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from importlib import resources
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

STRATEGY_ENV = "NL2SQL_STRATEGY"
PRODUCTION_STRATEGY = "s4"  # stratégie par défaut tant que le banc (phase 5) n'a pas tranché
Step = Literal["intent", "linking", "enriched_schema", "few_shot", "decomposition", "self_correction", "vote"]
_NAME = re.compile(r"^s[0-9]$")


class StrategyError(ValueError):
    """Stratégie inconnue ou fichier invalide."""


class Steps(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    intent: bool = False  # garde-fou d'intention : clarification ou abstention (F18)
    linking: bool = False  # schema linking : seules les vues utiles entrent dans le prompt
    enriched_schema: bool = False  # commentaires, valeurs d'exemple et glossaire (sinon DDL brut)
    few_shot: Annotated[int, Field(ge=0, le=8)] = 0  # nombre d'exemples validés les plus proches
    decomposition: bool = False  # plan en étapes avant le SQL
    self_correction: Annotated[int, Field(ge=0, le=2)] = 0  # nouvelles tentatives après une erreur
    candidates: Annotated[int, Field(ge=1, le=8)] = 1  # requêtes candidates, départagées par vote


class Strategy(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: Annotated[str, Field(min_length=2)]
    description: str
    model: str  # clé d'un modèle de la configuration tai_llm (remplaçable à l'appel)
    steps: Steps
    temperature: Annotated[float, Field(ge=0, le=2)] = 0.0  # premier candidat
    candidate_temperature: Annotated[float, Field(ge=0, le=2)] = 0.7  # candidats suivants
    seed: int = 20270127
    max_tokens: Annotated[int, Field(gt=0, le=8192)] = 2048

    @property
    def hash(self) -> str:
        canonical = json.dumps(self.model_dump(mode="json"), sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]

    def without(self, step: Step) -> Strategy:
        """Variante d'ablation : la stratégie privée d'une étape (protocole du banc, §3.1)."""
        disabled = {
            "intent": False,
            "linking": False,
            "enriched_schema": False,
            "few_shot": 0,
            "decomposition": False,
            "self_correction": 0,
        }
        update: dict[str, int] = {"candidates": 1} if step == "vote" else {step: disabled[step]}
        return self.model_copy(
            update={"name": f"{self.name}-sans-{step}", "steps": self.steps.model_copy(update=update)}
        )

    def with_model(self, model: str) -> Strategy:
        return self.model_copy(update={"model": model})


def load_strategy(name: str | None = None) -> Strategy:
    """Charge `strategies/<nom>.yaml` du paquet ; sans nom, NL2SQL_STRATEGY ou la stratégie de production."""
    name = name or os.environ.get(STRATEGY_ENV) or PRODUCTION_STRATEGY
    if not _NAME.match(name):
        msg = f"stratégie inconnue {name!r} : s0 à s6 attendu"
        raise StrategyError(msg)
    resource = resources.files("nl2sql").joinpath("strategies", f"{name}.yaml")
    try:
        data = yaml.safe_load(resource.read_text(encoding="utf-8"))
        return Strategy.model_validate({"name": name, **data})
    except FileNotFoundError:
        msg = f"stratégie inconnue {name!r} : s0 à s6 attendu"
        raise StrategyError(msg) from None
    except (yaml.YAMLError, ValidationError, TypeError) as error:
        msg = f"stratégie {name} invalide : {error}"
        raise StrategyError(msg) from error

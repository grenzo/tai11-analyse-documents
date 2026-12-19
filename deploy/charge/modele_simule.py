"""Modèle de langage simulé pour le test de charge : API compatible OpenAI, SQL préparé, délai réaliste.

Les quotas gratuits ne permettent pas 20 utilisateurs : seul le modèle est remplacé, le moteur, la
base et la pile sont ceux de production. Deux appels par question avec la stratégie S4 (choix des
vues, puis requête), chacun tiré entre la moitié et le double du délai médian.
"""

from __future__ import annotations

import json
import math
import os
import random
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

MEDIAN_S = float(os.environ.get("DELAI_MEDIAN_S", "1.5"))
REQUESTS = {
    "effectifs": "SELECT nom_ecole, part_femmes_pct FROM effectifs WHERE reseau_polytech "
    "AND source = 'defi' AND perimetre = 'cycle_ingenieur' AND sexe = 'T' AND est_derniere_campagne "
    "ORDER BY part_femmes_pct DESC",
    "salaires": "SELECT nom_ecole, formation, salaire_brut_median_eur FROM salaires WHERE sexe = 'T' "
    "AND promotion = 'derniere' AND avec_primes AND salaire_brut_median_eur IS NOT NULL "
    "ORDER BY salaire_brut_median_eur DESC LIMIT 5",
    "personnels": "SELECT nom_ecole, enseignants_chercheurs FROM personnels WHERE campagne = 2026 "
    "AND enseignants_chercheurs IS NOT NULL ORDER BY enseignants_chercheurs DESC LIMIT 3",
}


def answer(prompt: str, schema: str) -> dict[str, Any]:
    view = next((name for name in REQUESTS if f"[{name}]" in prompt), "effectifs")
    if '"views"' in schema:
        return {"notions": [], "views": [view]}
    return {"interpretation": f"Question sur : {view}.", "assumptions": [], "plan": [], "sql": REQUESTS[view]}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        time.sleep(MEDIAN_S * math.exp(random.uniform(-math.log(2), math.log(2))))  # noqa: S311 — délai
        # La question est le dernier message ; avant elle, les exemples citent aussi des vues.
        content = answer(str(body["messages"][-1]["content"]), json.dumps(body.get("response_format", "")))
        reply = {
            "id": "simule",
            "object": "chat.completion",
            "model": body["model"],
            "choices": [
                {
                    "index": 0,
                    "finish_reason": "stop",
                    "message": {"role": "assistant", "content": json.dumps(content)},
                }
            ],
            "usage": {"prompt_tokens": 1500, "completion_tokens": 100, "total_tokens": 1600},
        }
        data = json.dumps(reply).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args: Any) -> None:
        del format, args


class Server(ThreadingHTTPServer):
    request_queue_size = 128


if __name__ == "__main__":
    Server(("0.0.0.0", 9000), Handler).serve_forever()  # noqa: S104 — réseau Compose, machine jetable

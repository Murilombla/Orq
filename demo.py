"""Demonstração reproduzível. A coordenação usa fixtures, os cálculos são reais."""

import json
import sqlite3
from statistics import mean

from core.orchestrator import Orchestrator

SAMPLES = (20, 23, None, 26)


class Python:
    def ask(self, prompt):
        values = [v for v in SAMPLES if v is not None]
        return str(mean(values))


class SQL:
    def ask(self, prompt):
        db = sqlite3.connect(":memory:")
        try:
            db.execute("CREATE TABLE sensor (temp REAL)")
            db.executemany("INSERT INTO sensor VALUES (?)", [(x,) for x in SAMPLES])
            return str(db.execute("SELECT AVG(temp) FROM sensor").fetchone()[0])
        finally:
            db.close()


class Coordinator:
    def ask(self, prompt):
        if prompt.startswith("Escolha"):
            return json.dumps(
                {
                    "tarefas": {
                        "python": "Calcule com statistics.mean",
                        "sql": "Calcule com AVG",
                    },
                    "motivo": "Conferência por métodos independentes.",
                    "sandbox": False,
                }
            )
        results = json.loads(prompt.splitlines()[-1])["respostas"]
        if set(results) != {"python", "sql"} or float(results["python"]) != float(
            results["sql"]
        ):
            return "Sem consenso. Revise as medições."
        return f"Média confirmada por Python e SQLite: {results['sql']} °C."


def trace(event, data):
    if event == "plano_pronto":
        print("Plano:", " + ".join(data["agentes"]))
    elif event == "agente_finalizado":
        print(data["nome"], "OK" if data["sucesso"] else "erro")


def run(on_event=trace):
    return Orchestrator(
        Coordinator(), {"python": Python(), "sql": SQL()}, on_event
    ).executar(
        f"Qual é a temperatura média das leituras {SAMPLES}, ignorando valores ausentes?"
    )


if __name__ == "__main__":
    print("orq | demonstração offline, sem modelos externos")
    print(run())

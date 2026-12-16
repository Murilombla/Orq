"""Adaptadores opcionais. As CLIs gerenciam a própria autenticação."""

import shutil
import subprocess
import tempfile
from dataclasses import dataclass


@dataclass(frozen=True)
class OllamaAgent:
    name: str

    def ask(self, prompt):
        import requests

        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": self.name,
                "stream": False,
                "messages": [
                    {
                        "role": "system",
                        "content": "Você é um agente do orq. Responda em português do Brasil.",
                    },
                    {"role": "user", "content": prompt},
                ],
                "options": {"temperature": 0.1},
            },
            timeout=(5, 180),
        )
        response.raise_for_status()
        return response.json()["message"]["content"].strip()


@dataclass(frozen=True)
class CliAgent:
    name: str

    def ask(self, prompt):
        options = {
            "codex": ["exec", "--skip-git-repo-check", "--sandbox", "read-only", "-"],
            "gemini": ["-p", "Responda à solicitação recebida via entrada padrão."],
        }
        if self.name not in options:
            raise ValueError("CLI desconhecida")
        binary = shutil.which(self.name)
        if not binary:
            raise RuntimeError(f"{self.name} não encontrado no PATH")
        with tempfile.TemporaryDirectory(prefix="orq-") as directory:
            proc = subprocess.run(
                [binary, *options[self.name]],
                input=prompt,
                cwd=directory,
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                timeout=180,
            )
        if proc.returncode:
            raise RuntimeError(
                f"{self.name} retornou erro {proc.returncode}. Verifique sua sessão na CLI."
            )
        return proc.stdout.strip()

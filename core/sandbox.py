"""Execução opcional de trechos Python em contêiner descartável."""

import subprocess
import uuid

IMAGE = "python:3.12-alpine"


def run_python(code, timeout=8):
    if len(code.encode()) > 16384:
        return {"sucesso": False, "erro": "Bloco maior que 16 KiB.", "stdout": ""}
    name = "orq-" + uuid.uuid4().hex
    # O processo pai lê somente o começo da saída e impõe o prazo dentro do contêiner.
    wrapper = (
        "import subprocess,sys,tempfile\n"
        "with tempfile.TemporaryFile() as out:\n"
        " p=subprocess.run([sys.executable,'-I','-B','-'],input=sys.stdin.buffer.read(),stdout=out,stderr=out,timeout="
        + str(int(timeout))
        + ")\n"
        " out.seek(0);sys.stdout.buffer.write(out.read(4096));sys.exit(p.returncode)"
    )
    command = [
        "docker",
        "run",
        "--rm",
        "--pull=never",
        "--name",
        name,
        "-i",
        "--network=none",
        "--read-only",
        "--user=65534:65534",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--pids-limit=32",
        "--memory=128m",
        "--cpus=0.5",
        "--tmpfs=/tmp:rw,noexec,nosuid,size=4m",
        "--ulimit",
        "fsize=1048576:1048576",
        IMAGE,
        "python",
        "-I",
        "-B",
        "-c",
        wrapper,
    ]
    try:
        result = subprocess.run(
            command,
            input=code,
            timeout=timeout + 6,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
        )
    except subprocess.TimeoutExpired:
        try:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass
        return {"sucesso": False, "erro": "Tempo limite excedido.", "stdout": ""}
    except OSError:
        return {
            "sucesso": False,
            "erro": "Docker indisponível. Código não executado.",
            "stdout": "",
        }
    ok = result.returncode == 0
    error = (
        ""
        if ok
        else (
            "Contêiner indisponível. Verifique o Docker e a imagem local."
            if result.returncode == 125
            else (result.stdout or result.stderr or "Falha de execução")[:4096]
        )
    )
    return {"sucesso": ok, "erro": error, "stdout": result.stdout[:4096] if ok else ""}

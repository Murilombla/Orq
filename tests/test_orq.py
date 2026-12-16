import json
import threading
import unittest
from subprocess import CompletedProcess, TimeoutExpired
from unittest.mock import Mock, patch

import demo
from core.agents import CliAgent
from core.orchestrator import AUTO, Orchestrator
from core.sandbox import run_python


def agent(reply):
    return Mock(ask=Mock(return_value=reply))


class OrqTest(unittest.TestCase):
    def test_offline(self):
        self.assertIn("23.0", demo.run(None))

    def test_partial_demo(self):
        with patch.object(demo.SQL, "ask", side_effect=TimeoutError):
            self.assertIn("Sem consenso", demo.run(None))

    def test_parallel_and_order(self):
        gate = threading.Barrier(2, timeout=3)

        def answer(prompt):
            gate.wait()
            return prompt

        agents = {k: Mock(ask=answer) for k in ["a", "b"]}
        answers = Orchestrator(None, agents).executar_agentes(
            "pedido", {"a": "planejar", "b": "conferir"}
        )
        self.assertEqual(list(answers), ["a", "b"])
        self.assertIn("planejar", answers["a"])
        self.assertIn("conferir", answers["b"])

    def test_bad_plan(self):
        for text in ["x", "[]", '{"tarefas": {"unknown":"x"}}', '{"tarefas":null}']:
            plan = Orchestrator(
                agent(text), {"local": agent("ok")}, modo=AUTO
            ).criar_plano("pedido")
            self.assertEqual(plan["agentes"], ["local"])
            self.assertFalse(plan["sandbox"])

    def test_limit(self):
        names = "abcd"
        plan = json.dumps({"tarefas": {n: "task" for n in names}, "sandbox": True})
        orch = Orchestrator(agent("```json\n" + plan + "\n```"), dict.fromkeys(names))
        self.assertEqual(orch.criar_plano("q")["agentes"], list("abc"))
        self.assertFalse(orch.criar_plano("q")["sandbox"])

    def test_explicit_boolean(self):
        orch = Orchestrator(
            agent('{"tarefas":{"a":"task"},"sandbox":"false"}'), {"a": None}, modo=AUTO
        )
        self.assertFalse(orch.criar_plano("q")["sandbox"])

    def test_all_failed(self):
        with self.assertRaises(RuntimeError):
            Orchestrator(None, {"a": agent("")}).executar_agentes("q", {"a": "task"})

    @patch(
        "core.orchestrator.run_python", return_value={"sucesso": True, "stdout": "42"}
    )
    def test_only_explicit_python(self, run):
        orch = Orchestrator(None, {"a": None})
        self.assertFalse(orch.testar_codigos({"a": "```javascript\nlet a=1\n```"}))
        orch.testar_codigos({"a": "```python\nprint(42)\n```"})
        run.assert_called_once_with("print(42)\n")

    @patch("core.sandbox.subprocess.run", side_effect=FileNotFoundError)
    def test_no_docker(self, run):
        self.assertFalse(run_python("print(1)")["sucesso"])
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0][0], "docker")

    @patch(
        "core.sandbox.subprocess.run", side_effect=[TimeoutExpired("docker", 10), None]
    )
    def test_cleanup(self, run):
        self.assertFalse(run_python("print(1)")["sucesso"])
        cmd = run.call_args_list[0].args[0]
        self.assertIn("--network=none", cmd)
        self.assertIn("--read-only", cmd)
        self.assertEqual(
            run.call_args.args[0], ["docker", "rm", "-f", cmd[cmd.index("--name") + 1]]
        )

    @patch("core.agents.shutil.which", return_value="codex")
    @patch("core.agents.subprocess.run", return_value=CompletedProcess([], 0, "OK", ""))
    def test_codex_stdin(self, run, which):
        self.assertEqual(CliAgent("codex").ask("uma pergunta"), "OK")
        self.assertEqual(run.call_args.kwargs["input"], "uma pergunta")
        self.assertNotIn("uma pergunta", run.call_args.args[0])

    def test_disagreement(self):
        with patch.object(demo.SQL, "ask", return_value="24"):
            self.assertIn("Sem consenso", demo.run(None))

    def test_empty_question(self):
        with self.assertRaises(ValueError):
            Orchestrator(None, {"a": None}).executar("   ")

    @patch(
        "core.orchestrator.run_python",
        return_value={"sucesso": True, "stdout": "42", "erro": ""},
    )
    def test_full_auto(self, run):
        coordinator = Mock()
        coordinator.ask.side_effect = [
            '{"tarefas":{"a":"calcule"},"sandbox":true}',
            "42",
        ]
        orch = Orchestrator(
            coordinator, {"a": agent("```py\nprint(42)\n```")}, modo=AUTO
        )
        self.assertEqual(orch.executar("6*7"), "42")
        run.assert_called_once()
        self.assertIn('"stdout": "42"', coordinator.ask.call_args.args[0])

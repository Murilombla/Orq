# orq

**Orquestrador de agentes de IA em Python** · Ollama · Gemini CLI · Codex CLI · Docker

Um pedido pode exigir mais de uma abordagem. O **orq** usa um modelo local para distribuir tarefas entre até três agentes, executá-las em paralelo e combinar as respostas. A interface mostra quem participou, quais etapas falharam e se houve execução de código.

## Experimente em um minuto

A demonstração usa apenas a biblioteca padrão do Python 3.10 ou superior. Não precisa de conta, chave de API ou modelo instalado.

```bash
python demo.py
```

Qual é a temperatura média de um sensor que registrou **20, 23, uma leitura ausente e 26 °C**? Um agente calcula a média com Python e outro usa uma consulta SQL em memória. O coordenador compara os resultados. Se um cálculo falhar ou os valores divergirem, a demonstração sinaliza a falta de consenso.

```text
Plano: python + sql
python OK
sql OK
Média confirmada por Python e SQLite: 23.0 °C.
```

O plano e a síntese desta demonstração são determinísticos. Os cálculos e a execução concorrente são reais. A ordem de conclusão pode variar.

## Como funciona

```mermaid
flowchart LR
    A[Pedido] --> B[Coordenador local]
    B --> C[Modelo local]
    B --> D[Gemini CLI]
    B --> E[Codex CLI]
    C & D & E --> F[Respostas]
    F --> G[Síntese local]
    F -. Python opcional .-> H[Docker]
    H --> G
    G --> I[Resposta final]
```

1. O coordenador cria um plano em JSON. O programa aceita apenas agentes habilitados e limita a seleção a três. Se o plano for inválido, o primeiro agente disponível assume a tarefa sem executar código.
2. Cada agente recebe o pedido e uma subtarefa. O orquestrador acompanha a conclusão com `as_completed` e mantém a ordem do plano na síntese.
3. Se um agente falhar, os outros podem concluir o trabalho. Quando nenhum responde, a aplicação informa a falha.
4. O coordenador recebe os resultados e eventuais saídas dos testes. Uma execução bem-sucedida, por si só, não prova que a resposta está correta.

## Interface desktop

Instale Python com Tk e o [Ollama](https://ollama.com/). Em um terminal na pasta do projeto, crie um ambiente virtual.

```bash
python -m venv .venv
# Linux e macOS
source .venv/bin/activate
# Windows PowerShell, em vez de source
# .venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
ollama pull qwen2.5
python app.py
```

O servidor do Ollama deve estar ativo em `localhost:11434`. Para usar o segundo modelo, rode `ollama pull llama3`. Comece no modo Manual com o Qwen e experimente o mesmo pedido em Semi-Auto.

| Modo | Comportamento |
| --- | --- |
| Manual | O modelo local responde diretamente. |
| Semi-Auto | O coordenador planeja, distribui tarefas e sintetiza as respostas. |
| Auto (Sandbox Híbrido) | Também permite testar o primeiro bloco Python identificado por resposta, quando o plano solicita essa etapa. |

**Serviços externos.** Gemini e Codex ficam desmarcados por padrão. Para usá-los, instale e autentique cada CLI separadamente e habilite-a na barra lateral. O pedido e a subtarefa podem ser enviados ao serviço selecionado. As permissões e os custos dessas ferramentas dependem da configuração local e da conta. O orq não gerencia credenciais.

**Execução opcional.** Prepare a imagem com `docker pull python:3.12-alpine` antes de usar o modo Auto. A execução usa um contêiner descartável sem rede ou pastas do computador montadas, com limites de memória, processos e tempo. Sem Docker ou sem a imagem local, a validação falha sem executar Python no host. Esses limites se aplicam aos blocos de código, não às CLIs. Contêineres não eliminam todos os riscos. Use o Semi-Auto se não quiser executar código gerado.

## Testes

```bash
python -m unittest discover -s tests -v
```

A suíte cobre concorrência, planos inválidos, falhas parciais, limite de agentes, divergências de cálculo e execução opcional. As integrações com ferramentas externas são simuladas. Os testes não medem a qualidade de respostas de modelos reais.

| Arquivo | Responsabilidade |
| --- | --- |
| [app.py](app.py) | Interface desktop, seleção de agentes e painel de progresso |
| [core/orchestrator.py](core/orchestrator.py) | Planejamento, execução concorrente e síntese |
| [core/agents.py](core/agents.py) | Adaptadores para Ollama e CLIs |
| [core/sandbox.py](core/sandbox.py) | Execução opcional em Docker |
| [demo.py](demo.py) | Demonstração reproduzível com Python e SQLite |

Desenvolvido por [Murilo Hashimoto Ribeiro](https://github.com/Murilombla).

"""Interface desktop do orq."""

import threading

import customtkinter as ctk

from core.agents import CliAgent, OllamaAgent
from core.orchestrator import Orchestrator

PALETAS = {
    "Dark": {
        "fundo": "#1A1B26",
        "painel": "#24283B",
        "chat": "#16161E",
        "texto": "#C0CAF5",
        "destaque": "#7AA2F7",
        "pensamento": "#565F89",
        "sucesso": "#9ECE6A",
        "alerta": "#E0AF68",
        "erro": "#FF5555",
    },
    "Light": {
        "fundo": "#F0F0F0",
        "painel": "#E0E0E0",
        "chat": "#FFFFFF",
        "texto": "#333333",
        "destaque": "#3B82F6",
        "pensamento": "#8C8C8C",
        "sucesso": "#10B981",
        "alerta": "#F59E0B",
        "erro": "#EF4444",
    },
}


class OrqApp(ctk.CTk):
    def __init__(self):

        super().__init__()

        self.title("orq • Orquestrador de IA")

        self.geometry("1120x760")

        self.tema_atual = "Dark"

        self.cards_agentes = {}

        # GRID PRINCIPAL

        self.grid_rowconfigure(0, weight=1)

        self.grid_columnconfigure(1, weight=1)

        # SIDEBAR

        self.menu_lateral = ctk.CTkFrame(self, width=310, corner_radius=0)

        self.menu_lateral.grid(row=0, column=0, sticky="nsew")

        ctk.CTkLabel(self.menu_lateral, text="orq", font=("Segoe UI", 32, "bold")).pack(
            pady=(24, 10)
        )

        # IA CHEFE

        ctk.CTkLabel(
            self.menu_lateral, text="Modelo coordenador", font=("Segoe UI", 11, "bold")
        ).pack(pady=(5, 2))

        self.seletor_chefe = ctk.CTkOptionMenu(
            self.menu_lateral, values=["Qwen 2.5", "Llama 3"]
        )

        self.seletor_chefe.pack(padx=15, pady=5)

        self.seletor_chefe.set("Qwen 2.5")

        # TEMA

        ctk.CTkLabel(
            self.menu_lateral, text="Aparência", font=("Segoe UI", 11, "bold")
        ).pack(pady=(20, 2))

        self.seletor_tema = ctk.CTkOptionMenu(
            self.menu_lateral, values=["Dark", "Light"], command=self.mudar_tema
        )

        self.seletor_tema.pack(padx=15, pady=5)

        self.seletor_tema.set("Dark")

        ctk.CTkLabel(
            self.menu_lateral, text="Agentes adicionais", font=("Segoe UI", 14, "bold")
        ).pack(pady=(28, 12))
        self.extras = {}
        for key, label in [
            ("local", "Outro modelo local"),
            ("gemini", "Gemini CLI"),
            ("codex", "Codex CLI"),
        ]:
            option = ctk.CTkCheckBox(self.menu_lateral, text=label)
            option.pack(anchor="w", padx=22, pady=7)
            self.extras[key] = option
        ctk.CTkLabel(
            self.menu_lateral,
            wraplength=190,
            justify="left",
            text="Os agentes externos podem receber o pedido. Ative apenas os serviços que deseja usar.",
        ).pack(padx=16, pady=12)
        # ÁREA PRINCIPAL

        self.area_principal = ctk.CTkFrame(self, fg_color="transparent")

        self.area_principal.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

        self.area_principal.grid_rowconfigure(2, weight=1)

        self.area_principal.grid_columnconfigure(0, weight=1)

        # TOP BAR

        self.top_bar = ctk.CTkFrame(self.area_principal, height=50)

        self.top_bar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        self.modo_op = ctk.CTkSegmentedButton(
            self.top_bar,
            values=["Manual", "Semi-Auto", "Auto (Sandbox Híbrido)"],
            command=self.ao_mudar_modo,
        )

        self.modo_op.pack(side="left", padx=15, pady=10)

        self.modo_op.set("Manual")

        # PAINEL PROCESSAMENTO

        self.painel_processamento = ctk.CTkFrame(self.area_principal, corner_radius=10)

        self.painel_processamento.grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10)
        )

        self.frame_conteudo_painel = ctk.CTkFrame(
            self.painel_processamento, fg_color="transparent"
        )

        self.frame_conteudo_painel.pack(fill="x", expand=True)

        self.mostrar_placeholder_painel(
            "Modo Manual: resposta direta da IA coordenadora, sem orquestração."
        )

        # CHAT

        self.chat_area = ctk.CTkTextbox(
            self.area_principal, font=("Segoe UI", 14), wrap="word"
        )

        self.chat_area.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(0, 15))

        self.chat_area.configure(state="disabled")

        # ENTRADA

        self.entrada = ctk.CTkEntry(
            self.area_principal,
            placeholder_text=("Envie seu comando, código ou dúvida..."),
            height=50,
        )

        self.entrada.grid(row=3, column=0, sticky="ew", padx=(0, 10))

        self.entrada.bind("<Return>", self.enviar)

        # BOTÃO

        self.btn_enviar = ctk.CTkButton(
            self.area_principal,
            text="Enviar",
            width=130,
            height=50,
            command=self.enviar,
        )

        self.btn_enviar.grid(row=3, column=1)

        # TEMA

        self.mudar_tema("Dark")

    # TEMA

    def mudar_tema(self, tema):

        self.tema_atual = tema

        ctk.set_appearance_mode(tema)

        cor = PALETAS[tema]

        self.configure(fg_color=cor["fundo"])

        self.menu_lateral.configure(fg_color=cor["painel"])

        self.painel_processamento.configure(fg_color=cor["painel"])

        self.chat_area.configure(fg_color=cor["chat"], text_color=cor["texto"])

        self.entrada.configure(fg_color=cor["chat"], text_color=cor["texto"])

        self.btn_enviar.configure(fg_color=cor["destaque"])

        self.chat_area.tag_config("usuario", foreground=cor["destaque"])

        self.chat_area.tag_config("pensamento", foreground=cor["pensamento"])

        self.chat_area.tag_config("sucesso", foreground=cor["sucesso"])

        self.chat_area.tag_config("alerta", foreground=cor["alerta"])

        self.chat_area.tag_config("erro", foreground=cor["erro"])

    # PAINEL

    def limpar_painel_processamento(self):

        for widget in self.frame_conteudo_painel.winfo_children():
            widget.destroy()

        self.cards_agentes = {}

    def mostrar_placeholder_painel(self, texto):

        self.limpar_painel_processamento()

        ctk.CTkLabel(
            self.frame_conteudo_painel,
            text=texto,
            font=("Segoe UI", 12),
            text_color=(PALETAS[self.tema_atual]["pensamento"]),
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=12, pady=12)

    def preparar_painel_execucao(self):

        self.limpar_painel_processamento()

        self.lbl_plano = ctk.CTkLabel(
            self.frame_conteudo_painel,
            text="📋 Planejando...",
            font=("Segoe UI", 12),
            justify="left",
            anchor="w",
        )

        self.lbl_plano.pack(fill="x", padx=12, pady=(10, 6))

        self.frame_agentes_row = ctk.CTkFrame(
            self.frame_conteudo_painel, fg_color="transparent"
        )

        self.frame_agentes_row.pack(fill="x", padx=8, pady=4)

        self.frame_sandbox_row = ctk.CTkFrame(
            self.frame_conteudo_painel, fg_color="transparent"
        )

        self.frame_sandbox_row.pack(fill="x", padx=8, pady=(4, 10))

    def criar_ou_atualizar_card_agente(self, nome, status_texto, cor):

        if nome not in self.cards_agentes:
            card = ctk.CTkFrame(self.frame_agentes_row, corner_radius=8)

            card.pack(side="left", padx=6, pady=4)

            ctk.CTkLabel(card, text=nome, font=("Segoe UI", 12, "bold")).pack(
                padx=12, pady=(8, 2)
            )

            lbl_status = ctk.CTkLabel(
                card, text=status_texto, font=("Segoe UI", 11), text_color=cor
            )

            lbl_status.pack(padx=12, pady=(0, 8))

            self.cards_agentes[nome] = {"card": card, "lbl_status": lbl_status}

        else:
            self.cards_agentes[nome]["lbl_status"].configure(
                text=status_texto, text_color=cor
            )

    def adicionar_item_sandbox(self, agente, indice, sucesso):

        cor = (
            PALETAS[self.tema_atual]["sucesso"]
            if sucesso
            else PALETAS[self.tema_atual]["erro"]
        )

        simbolo = "✓" if sucesso else "✗"

        ctk.CTkLabel(
            self.frame_sandbox_row,
            text=(f"{simbolo} {agente} · bloco {indice}"),
            font=("Segoe UI", 11),
            text_color=cor,
        ).pack(side="left", padx=6, pady=2)

    # EVENTOS ORQUESTRADOR

    def processar_evento_ui(self, tipo, dados):

        if tipo == "plano_pronto":
            self.preparar_painel_execucao()

            agentes_txt = ", ".join(dados.get("agentes", []))

            sandbox = dados.get("sandbox", False)

            self.lbl_plano.configure(
                text=(
                    f"📋 Agentes selecionados: "
                    f"{agentes_txt}\n"
                    f"{dados.get('motivo', '')}\n"
                    f"🧪 Sandbox: "
                    f"{'ATIVADO' if sandbox else 'DESATIVADO'}"
                )
            )

            return

        if tipo == "agente_iniciado":
            self.criar_ou_atualizar_card_agente(
                dados.get("nome", ""),
                "⏳ Processando...",
                PALETAS[self.tema_atual]["destaque"],
            )

            return

        if tipo == "agente_finalizado":
            sucesso = dados.get("sucesso", True)

            self.criar_ou_atualizar_card_agente(
                dados.get("nome", ""),
                ("✅ Concluído" if sucesso else "❌ Erro"),
                (
                    PALETAS[self.tema_atual]["sucesso"]
                    if sucesso
                    else PALETAS[self.tema_atual]["erro"]
                ),
            )

            return

        if tipo == "sandbox_resultado":
            item = dados.get("item", {})

            self.adicionar_item_sandbox(
                item.get("agente", ""),
                item.get("indice", 0),
                item.get("sucesso", False),
            )

            return

        if tipo == "sintese_iniciada":
            if hasattr(self, "lbl_plano"):
                texto_atual = self.lbl_plano.cget("text")

                if "Sintetizando" not in texto_atual:
                    self.lbl_plano.configure(
                        text=(texto_atual + "\n🧠 Sintetizando resposta final...")
                    )

            return

    def ao_evento_orquestrador(self, tipo, dados):

        self.after(0, lambda t=tipo, d=dados: self.processar_evento_ui(t, d))

    # CHAT

    def escrever_chat(self, texto, tag=None):

        def inserir():

            self.chat_area.configure(state="normal")

            if tag:
                self.chat_area.insert("end", texto, tag)

            else:
                self.chat_area.insert("end", texto)

            self.chat_area.yview("end")

            self.chat_area.configure(state="disabled")

        self.after(0, inserir)

    # MODO

    def ao_mudar_modo(self, novo_modo):

        self.chat_area.configure(state="normal")

        self.chat_area.insert(
            "end", f"🔄 MODO ALTERADO PARA: {novo_modo.upper()}\n\n", "alerta"
        )

        descricoes = {
            "Manual": "Chat direto com a IA coordenadora local.",
            "Semi-Auto": "A IA coordenadora seleciona somente "
            "os agentes necessários. "
            "Não utiliza Sandbox.",
            "Auto (Sandbox Híbrido)": "O modo Auto pode executar código gerado em Docker. "
            "Os agentes trabalham em paralelo "
            "e o Sandbox só é utilizado quando "
            "a IA coordenadora determinar que a validação "
            "realmente é necessária.",
        }

        self.chat_area.insert("end", descricoes.get(novo_modo, ""), "pensamento")

        self.chat_area.insert("end", "\n\n")

        self.chat_area.configure(state="disabled")

        if novo_modo == "Manual":
            self.mostrar_placeholder_painel(
                "Modo Manual: resposta direta da IA coordenadora, sem orquestração."
            )

        else:
            self.mostrar_placeholder_painel(
                "Envie uma mensagem para iniciar a orquestração."
            )

    # CRIAÇÃO DOS AGENTES

    def criar_agentes(self):
        primary = "qwen" if "Qwen" in self.seletor_chefe.get() else "llama"
        secondary = "llama" if primary == "qwen" else "qwen"
        models = {"qwen": OllamaAgent("qwen2.5"), "llama": OllamaAgent("llama3")}
        agents = {primary: models[primary]}
        if self.extras["local"].get():
            agents[secondary] = models[secondary]
        for provider in ("gemini", "codex"):
            if self.extras[provider].get():
                agents[provider] = CliAgent(provider)
        return models[primary], agents

    # ORQUESTRADOR

    def executar_orquestrador(self, pergunta, chefe, agentes, modo_atual):

        try:
            orchestrator = Orchestrator(
                chefe, agentes, on_event=(self.ao_evento_orquestrador), modo=modo_atual
            )

            resposta = orchestrator.executar(pergunta)

            self.escrever_chat("\n🤖 RESPOSTA FINAL:\n", "sucesso")

            self.escrever_chat(resposta)

            self.escrever_chat("\n\n")

        except Exception as e:
            self.escrever_chat("\n❌ ERRO NO ORQUESTRADOR:\n", "erro")

            self.escrever_chat(str(e))

            self.escrever_chat("\n\n")

        finally:
            self.after(0, lambda: self.btn_enviar.configure(state="normal"))

    # ENVIAR

    def enviar(self, event=None):

        if self.btn_enviar.cget("state") == "disabled":
            return
        mensagem = self.entrada.get()

        if not mensagem.strip():
            return

        self.escrever_chat("━" * 60 + "\n\n", "pensamento")

        self.escrever_chat(f"👤 VOCÊ:\n{mensagem}\n\n", "usuario")

        self.entrada.delete(0, "end")

        self.btn_enviar.configure(state="disabled")

        modo = self.modo_op.get()
        chefe, agentes = self.criar_agentes()

        # MANUAL

        if modo == "Manual":
            self.mostrar_placeholder_painel(
                "Modo Manual: resposta direta da IA coordenadora, sem orquestração."
            )

            def manual():

                try:
                    self.escrever_chat(
                        f"🤖 RESPOSTA DIRETA ({chefe.name}):\n", "sucesso"
                    )

                    resposta = chefe.ask(mensagem)

                    self.escrever_chat(resposta)

                    self.escrever_chat("\n\n")

                except Exception as e:
                    self.escrever_chat(f"❌ ERRO: {e}\n", "erro")

                finally:
                    self.after(0, lambda: self.btn_enviar.configure(state="normal"))

            threading.Thread(target=manual, daemon=True).start()

            return

        # ORQUESTRAÇÃO

        self.mostrar_placeholder_painel("🧠 IA coordenadora analisando a tarefa...")

        threading.Thread(
            target=self.executar_orquestrador,
            args=(mensagem, chefe, agentes, modo),
            daemon=True,
        ).start()


# EXECUÇÃO

if __name__ == "__main__":
    app = OrqApp()

    app.mainloop()

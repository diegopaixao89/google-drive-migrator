#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Migrador de Google Drive — Identidade Visual Raiz Educação
Versão 2.0 | Paleta: Laranja #CF480C + Azul #1666DB | Dark mode

Dependências extras (opcionais, melhoram a experiência):
    pip install CTkMessagebox CTkToolTip

Autor: Claude Code + Diego Paixão
Data: 03/03/2026
"""

try:
    import customtkinter as ctk
except ImportError:
    print("❌ CustomTkinter não instalado!")
    print("Execute: pip install customtkinter")
    exit(1)

try:
    from CTkMessagebox import CTkMessagebox
    _HAS_MSGBOX = True
except ImportError:
    _HAS_MSGBOX = False

# CTkToolTip 0.8 tem conflito com CustomTkinter 5.2.2 (DPI scaling tracker)
_HAS_TOOLTIP = False

from tkinter import messagebox as _tk_msg
import threading
import queue
import os
import re
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build

# ─── Aparência ────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ─── Paleta Raiz Educação ─────────────────────────────────────────────────────
C = {
    # Backgrounds
    "bg":               "#0f1117",
    "card":             "#161c28",
    "card_alt":         "#121826",
    "border":           "#2a3348",
    "hover":            "#1d2438",

    # Marca Raiz Educação
    "primary":          "#CF480C",   # Laranja — CTA principal
    "primary_hover":    "#b53d0a",
    "primary_dim":      "#3d1a08",   # Fundo sutil laranja
    "secondary":        "#1666DB",   # Azul — ações secundárias
    "secondary_hover":  "#1259c4",
    "secondary_dim":    "#0c1f42",

    # Status
    "success":          "#2ea043",
    "success_dim":      "#0d2818",
    "warning":          "#f0ad4e",
    "warning_dim":      "#2b1d08",
    "error":            "#da3633",
    "error_dim":        "#2d1111",

    # Texto
    "text":             "#e6edf3",
    "muted":            "#8b949e",
    "dim":              "#4d5566",
}

# ─── Escopos e painéis ────────────────────────────────────────────────────────
SCOPES = [
    'https://www.googleapis.com/auth/drive',
    'https://www.googleapis.com/auth/admin.directory.user',
]

PAINEIS = {
    'Raiz Educação': {
        'arquivo': 'credenciais/painel_raiz.json',
        'admin': 'diego.paixao@raizeducacao.com.br',
        'dominios': [
            'raizeducacao.com.br', 'colegioqi.com.br', 'matrizeducacao.com.br',
            'colegioleonardodavinci.com.br', 'cubo.global', 'crecheglobaltree.com.br',
            'unificado.com.br', 'americanobilingue.com.br',
        ],
    },
    'Sá Pereira': {
        'arquivo': 'credenciais/painel_sapereira.json',
        'admin': 'diego.paixao@escolasap.com.br',
        'dominios': ['sapereira.com.br', 'escolasap.com.br', 'edu.sapereira.com.br', 'profsap.com.br'],
    },
    'Apogeu': {
        'arquivo': 'credenciais/painel_apogeu.json',
        'admin': 'diego.paixao@colegioapogeu.com.br',
        'dominios': ['colegioapogeu.com.br', 'apogeu.com.br'],
    },
    'Integra': {
        'arquivo': 'credenciais/painel_integra.json',
        'admin': 'diego.paixao@escolaintegra.com',
        'dominios': ['escolaintegra.com', 'integraeducacao.com.br'],
    },
}

# ─── Helpers de UI ────────────────────────────────────────────────────────────

def _tooltip(widget, text):
    if _HAS_TOOLTIP:
        CTkToolTip(widget, message=text, delay=0.4, alpha=0.92)


def _confirmar(titulo, mensagem):
    if _HAS_MSGBOX:
        msg = CTkMessagebox(
            title=titulo, message=mensagem, icon="question",
            option_1="Sim", option_2="Não",
            button_color=C["primary"], button_hover_color=C["primary_hover"],
        )
        return msg.get() == "Sim"
    return _tk_msg.askyesno(titulo, mensagem)


def _alertar(titulo, mensagem):
    if _HAS_MSGBOX:
        CTkMessagebox(
            title=titulo, message=mensagem, icon="warning",
            button_color=C["primary"], button_hover_color=C["primary_hover"],
        )
    else:
        _tk_msg.showwarning(titulo, mensagem)


def _notificar(titulo, mensagem, sucesso=True):
    if _HAS_MSGBOX:
        CTkMessagebox(
            title=titulo, message=mensagem,
            icon="check" if sucesso else "cancel",
            button_color=C["success"] if sucesso else C["error"],
        )
    else:
        if sucesso:
            _tk_msg.showinfo(titulo, mensagem)
        else:
            _tk_msg.showerror(titulo, mensagem)


def _card_label(parent, titulo, row, col):
    """Mini card de estatística — retorna o label do valor."""
    frame = ctk.CTkFrame(parent, fg_color=C["card_alt"], corner_radius=8)
    frame.grid(row=row, column=col, padx=4, pady=2, sticky="ew")
    frame.columnconfigure(0, weight=1)
    ctk.CTkLabel(
        frame, text=titulo, font=ctk.CTkFont(size=9),
        text_color=C["muted"],
    ).grid(row=0, column=0, padx=10, pady=(8, 1))
    lbl = ctk.CTkLabel(
        frame, text="0", font=ctk.CTkFont(size=20, weight="bold"),
        text_color=C["text"],
    )
    lbl.grid(row=1, column=0, padx=10, pady=(0, 8))
    return lbl


def _section_bar(parent, color):
    """Barra colorida vertical usada no título de cada card."""
    return ctk.CTkFrame(parent, width=3, height=16, fg_color=color, corner_radius=2)


# ─── App principal ────────────────────────────────────────────────────────────

class MigradorRaiz(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title("Migrador Google Drive — Raiz Educação")
        self.geometry("1120x760")
        self.minsize(920, 640)
        self.configure(fg_color=C["bg"])

        # Variáveis de formulário
        self.email_origem    = ctk.StringVar()
        self.email_destino   = ctk.StringVar()
        self.painel_var      = ctk.StringVar(value="Raiz Educação")
        self.desativar_var   = ctk.BooleanVar(value=True)
        self.dry_run_var     = ctk.BooleanVar(value=False)

        # Estado da migração
        self._em_andamento = False

        # Filas inter-thread
        self._q_log  = queue.Queue()
        self._q_prog = queue.Queue()

        self._build()
        self.after(100, self._tick)

    # ─────────────────────────────────────────────────────────────────
    #  CONSTRUÇÃO DO LAYOUT
    # ─────────────────────────────────────────────────────────────────

    def _build(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self._build_header()
        self._build_body()

    # ── HEADER ──────────────────────────────────────────────────────

    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color=C["card"], corner_radius=0, height=58)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.grid_propagate(False)
        hdr.columnconfigure(1, weight=1)

        # Linha laranja no topo
        ctk.CTkFrame(hdr, height=3, corner_radius=0, fg_color=C["primary"]).place(
            relx=0, rely=0, relwidth=1
        )

        # Logo + título
        brand = ctk.CTkFrame(hdr, fg_color="transparent")
        brand.grid(row=0, column=0, padx=20, pady=12, sticky="w")

        ctk.CTkLabel(
            brand, text="🌱 Raiz Educação",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=C["primary"],
        ).pack(side="left")

        ctk.CTkFrame(brand, width=1, height=18, fg_color=C["border"]).pack(side="left", padx=10)

        ctk.CTkLabel(
            brand, text="Migrador Google Drive",
            font=ctk.CTkFont(size=13),
            text_color=C["text"],
        ).pack(side="left")

        # Badge de status (centro-direita)
        self._lbl_status_hdr = ctk.CTkLabel(
            hdr, text="● Pronto",
            font=ctk.CTkFont(size=11),
            text_color=C["success"],
        )
        self._lbl_status_hdr.grid(row=0, column=1, padx=20, sticky="e")

        # Botão tema
        self._btn_tema = ctk.CTkButton(
            hdr, text="🌙", width=34, height=34,
            fg_color="transparent", hover_color=C["hover"],
            text_color=C["muted"], corner_radius=8,
            command=self._toggle_tema,
        )
        self._btn_tema.grid(row=0, column=2, padx=16, pady=12)

    # ── BODY ────────────────────────────────────────────────────────

    def _build_body(self):
        body = ctk.CTkFrame(self, fg_color=C["bg"], corner_radius=0)
        body.grid(row=1, column=0, sticky="nsew", padx=18, pady=14)
        body.columnconfigure(0, weight=5)
        body.columnconfigure(1, weight=3)
        body.rowconfigure(0, weight=0)
        body.rowconfigure(1, weight=0)
        body.rowconfigure(2, weight=1)

        self._build_card_config(body)
        self._build_card_status(body)
        self._build_card_acoes(body)
        self._build_card_log(body)

    # ── CARD: CONFIGURAÇÕES ─────────────────────────────────────────

    def _build_card_config(self, parent):
        card = ctk.CTkFrame(parent, fg_color=C["card"], corner_radius=12)
        card.grid(row=0, column=0, rowspan=2, padx=(0, 8), sticky="nsew")
        card.columnconfigure(1, weight=1)

        # ── título
        row_titulo = ctk.CTkFrame(card, fg_color="transparent")
        row_titulo.grid(row=0, column=0, columnspan=2, padx=16, pady=(16, 10), sticky="ew")
        _section_bar(row_titulo, C["primary"]).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            row_titulo, text="Configurações",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=C["text"],
        ).pack(side="left")

        ctk.CTkFrame(card, height=1, fg_color=C["border"]).grid(
            row=1, column=0, columnspan=2, sticky="ew", padx=16
        )

        # ── Painel
        ctk.CTkLabel(
            card, text="Painel:", font=ctk.CTkFont(size=12), text_color=C["muted"],
        ).grid(row=2, column=0, padx=16, pady=(14, 4), sticky="w")

        self._cmb_painel = ctk.CTkComboBox(
            card,
            values=list(PAINEIS.keys()),
            variable=self.painel_var,
            fg_color=C["card_alt"],
            border_color=C["border"],
            button_color=C["primary"],
            button_hover_color=C["primary_hover"],
            dropdown_fg_color=C["card"],
            dropdown_hover_color=C["hover"],
            text_color=C["text"],
            height=36,
            corner_radius=8,
            command=self._on_painel,
        )
        self._cmb_painel.grid(row=2, column=1, padx=16, pady=(14, 4), sticky="ew")
        _tooltip(self._cmb_painel, "Selecione o painel correspondente ao domínio das contas")

        self._lbl_admin = ctk.CTkLabel(
            card, text="", font=ctk.CTkFont(size=10), text_color=C["dim"],
        )
        self._lbl_admin.grid(row=3, column=1, padx=16, sticky="w")
        self._on_painel()

        ctk.CTkFrame(card, height=1, fg_color=C["border"]).grid(
            row=4, column=0, columnspan=2, sticky="ew", padx=16, pady=10
        )

        # ── E-mail Origem
        ctk.CTkLabel(
            card, text="E-mail Origem:", font=ctk.CTkFont(size=12), text_color=C["muted"],
        ).grid(row=5, column=0, padx=16, pady=(4, 4), sticky="w")

        self._ent_origem = ctk.CTkEntry(
            card, textvariable=self.email_origem,
            placeholder_text="usuario.antigo@dominio.com.br",
            fg_color=C["card_alt"], border_color=C["border"],
            text_color=C["text"], height=36, corner_radius=8,
        )
        self._ent_origem.grid(row=5, column=1, padx=16, pady=(4, 4), sticky="ew")
        self._ent_origem.bind('<KeyRelease>', lambda _: self._validar('origem'))
        _tooltip(self._ent_origem, "E-mail da conta que será migrada (origem)")

        self._lbl_v_origem = ctk.CTkLabel(
            card, text="", font=ctk.CTkFont(size=10), text_color=C["muted"],
        )
        self._lbl_v_origem.grid(row=6, column=1, padx=16, sticky="w")

        # ── E-mail Destino
        ctk.CTkLabel(
            card, text="E-mail Destino:", font=ctk.CTkFont(size=12), text_color=C["muted"],
        ).grid(row=7, column=0, padx=16, pady=(8, 4), sticky="w")

        self._ent_destino = ctk.CTkEntry(
            card, textvariable=self.email_destino,
            placeholder_text="usuario.novo@dominio.com.br",
            fg_color=C["card_alt"], border_color=C["border"],
            text_color=C["text"], height=36, corner_radius=8,
        )
        self._ent_destino.grid(row=7, column=1, padx=16, pady=(8, 4), sticky="ew")
        self._ent_destino.bind('<KeyRelease>', lambda _: self._validar('destino'))
        _tooltip(self._ent_destino, "E-mail da conta que receberá os arquivos (destino)")

        self._lbl_v_destino = ctk.CTkLabel(
            card, text="", font=ctk.CTkFont(size=10), text_color=C["muted"],
        )
        self._lbl_v_destino.grid(row=8, column=1, padx=16, sticky="w")

        ctk.CTkFrame(card, height=1, fg_color=C["border"]).grid(
            row=9, column=0, columnspan=2, sticky="ew", padx=16, pady=12
        )

        # ── Opções
        ctk.CTkLabel(
            card, text="Opções:", font=ctk.CTkFont(size=12), text_color=C["muted"],
        ).grid(row=10, column=0, padx=16, pady=(0, 8), sticky="nw")

        opts = ctk.CTkFrame(card, fg_color="transparent")
        opts.grid(row=10, column=1, padx=12, pady=(0, 16), sticky="w")

        self._chk_desativar = ctk.CTkCheckBox(
            opts,
            text="Suspender conta de origem após migração",
            variable=self.desativar_var,
            fg_color=C["primary"], hover_color=C["primary_hover"],
            checkmark_color="#ffffff", text_color=C["text"],
            font=ctk.CTkFont(size=12),
        )
        self._chk_desativar.pack(anchor="w", pady=4)
        _tooltip(self._chk_desativar, "Suspende o usuário de origem no Google Workspace após migração bem-sucedida")

        self._chk_dry_run = ctk.CTkCheckBox(
            opts,
            text="Modo simulação (não executa, apenas testa)",
            variable=self.dry_run_var,
            fg_color=C["secondary"], hover_color=C["secondary_hover"],
            checkmark_color="#ffffff", text_color=C["text"],
            font=ctk.CTkFont(size=12),
        )
        self._chk_dry_run.pack(anchor="w", pady=4)
        _tooltip(self._chk_dry_run, "Simula toda a migração sem fazer alterações reais — ideal para testar")

    # ── CARD: STATUS ────────────────────────────────────────────────

    def _build_card_status(self, parent):
        card = ctk.CTkFrame(parent, fg_color=C["card"], corner_radius=12)
        card.grid(row=0, column=1, padx=(0, 0), pady=(0, 8), sticky="ew")
        card.columnconfigure(0, weight=1)

        # título
        row_titulo = ctk.CTkFrame(card, fg_color="transparent")
        row_titulo.grid(row=0, column=0, padx=16, pady=(16, 10), sticky="ew")
        _section_bar(row_titulo, C["secondary"]).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            row_titulo, text="Status",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=C["text"],
        ).pack(side="left")

        ctk.CTkFrame(card, height=1, fg_color=C["border"]).grid(
            row=1, column=0, sticky="ew", padx=16
        )

        self._lbl_progresso = ctk.CTkLabel(
            card, text="Aguardando...",
            font=ctk.CTkFont(size=11), text_color=C["muted"],
        )
        self._lbl_progresso.grid(row=2, column=0, padx=16, pady=(12, 6), sticky="w")

        self._progress_bar = ctk.CTkProgressBar(
            card, height=8,
            progress_color=C["primary"],
            fg_color=C["border"],
            corner_radius=4,
        )
        self._progress_bar.grid(row=3, column=0, padx=16, pady=(0, 12), sticky="ew")
        self._progress_bar.set(0)

        # Stats
        stats = ctk.CTkFrame(card, fg_color="transparent")
        stats.grid(row=4, column=0, padx=10, pady=(0, 16), sticky="ew")
        stats.columnconfigure((0, 1, 2), weight=1)

        self._lbl_total   = _card_label(stats, "TOTAL",   0, 0)
        self._lbl_sucesso = _card_label(stats, "SUCESSO",  0, 1)
        self._lbl_erro    = _card_label(stats, "ERRO",     0, 2)

        # Dar cores distintas às estatísticas
        self._lbl_sucesso.configure(text_color=C["success"])
        self._lbl_erro.configure(text_color=C["error"])

    # ── CARD: AÇÕES ─────────────────────────────────────────────────

    def _build_card_acoes(self, parent):
        card = ctk.CTkFrame(parent, fg_color=C["card"], corner_radius=12)
        card.grid(row=1, column=1, padx=0, pady=0, sticky="nsew")
        card.columnconfigure(0, weight=1)

        # título
        row_titulo = ctk.CTkFrame(card, fg_color="transparent")
        row_titulo.grid(row=0, column=0, padx=16, pady=(16, 10), sticky="ew")
        _section_bar(row_titulo, C["warning"]).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            row_titulo, text="Ações",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=C["text"],
        ).pack(side="left")

        ctk.CTkFrame(card, height=1, fg_color=C["border"]).grid(
            row=1, column=0, sticky="ew", padx=16
        )

        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.grid(row=2, column=0, padx=14, pady=14, sticky="ew")
        btns.columnconfigure(0, weight=1)

        # Testar Conexão
        self._btn_testar = ctk.CTkButton(
            btns, text="🔍  Testar Conexão",
            fg_color=C["secondary"], hover_color=C["secondary_hover"],
            text_color="#ffffff", height=36, corner_radius=8,
            font=ctk.CTkFont(size=12),
            command=self._testar_conexao,
        )
        self._btn_testar.grid(row=0, column=0, sticky="ew", pady=3)
        _tooltip(self._btn_testar, "Verifica autenticação e acesso às duas contas")

        # Listar Arquivos
        self._btn_listar = ctk.CTkButton(
            btns, text="📋  Listar Arquivos",
            fg_color=C["hover"], hover_color=C["border"],
            border_width=1, border_color=C["border"],
            text_color=C["text"], height=36, corner_radius=8,
            font=ctk.CTkFont(size=12),
            command=self._listar_arquivos,
        )
        self._btn_listar.grid(row=1, column=0, sticky="ew", pady=3)
        _tooltip(self._btn_listar, "Exibe os primeiros arquivos da conta de origem (sem alterações)")

        ctk.CTkFrame(btns, height=1, fg_color=C["border"]).grid(
            row=2, column=0, sticky="ew", pady=6
        )

        # Iniciar Migração — botão principal com cor brand
        self._btn_migrar = ctk.CTkButton(
            btns, text="🚀  Iniciar Migração",
            fg_color=C["primary"], hover_color=C["primary_hover"],
            text_color="#ffffff", height=42, corner_radius=8,
            font=ctk.CTkFont(size=13, weight="bold"),
            state="disabled",
            command=self._iniciar_migracao,
        )
        self._btn_migrar.grid(row=3, column=0, sticky="ew", pady=3)
        _tooltip(self._btn_migrar, "Inicia a transferência de arquivos. Habilite após testar a conexão.")

        # Cancelar
        self._btn_cancelar = ctk.CTkButton(
            btns, text="✕  Cancelar",
            fg_color=C["error_dim"], hover_color=C["error"],
            text_color=C["error"], height=36, corner_radius=8,
            font=ctk.CTkFont(size=12),
            state="disabled",
            command=self._cancelar_migracao,
        )
        self._btn_cancelar.grid(row=4, column=0, sticky="ew", pady=3)

        ctk.CTkFrame(btns, height=1, fg_color=C["border"]).grid(
            row=5, column=0, sticky="ew", pady=6
        )

        # Relatórios
        ctk.CTkButton(
            btns, text="📊  Ver Relatórios",
            fg_color="transparent", hover_color=C["hover"],
            text_color=C["muted"], height=32, corner_radius=8,
            font=ctk.CTkFont(size=11),
            border_width=1, border_color=C["border"],
            command=self._abrir_relatorios,
        ).grid(row=6, column=0, sticky="ew", pady=3)

    # ── CARD: LOG ───────────────────────────────────────────────────

    def _build_card_log(self, parent):
        card = ctk.CTkFrame(parent, fg_color=C["card"], corner_radius=12)
        card.grid(row=2, column=0, columnspan=2, pady=(10, 0), sticky="nsew")
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)

        # título + botão limpar
        row_titulo = ctk.CTkFrame(card, fg_color="transparent")
        row_titulo.grid(row=0, column=0, padx=16, pady=(12, 6), sticky="ew")
        row_titulo.columnconfigure(0, weight=1)

        titulo_esq = ctk.CTkFrame(row_titulo, fg_color="transparent")
        titulo_esq.pack(side="left")
        _section_bar(titulo_esq, C["muted"]).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            titulo_esq, text="Log de Operações",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=C["text"],
        ).pack(side="left")

        ctk.CTkButton(
            row_titulo, text="Limpar",
            width=58, height=24,
            fg_color="transparent", hover_color=C["hover"],
            text_color=C["muted"], font=ctk.CTkFont(size=10),
            border_width=1, border_color=C["border"], corner_radius=6,
            command=self._limpar_log,
        ).pack(side="right")

        self._log_box = ctk.CTkTextbox(
            card,
            font=ctk.CTkFont(family="Consolas", size=10),
            fg_color=C["card_alt"],
            text_color=C["muted"],
            border_width=0,
            corner_radius=0,
        )
        self._log_box.grid(row=1, column=0, padx=2, pady=(0, 2), sticky="nsew")

        # Mensagem inicial
        self._log_box.insert("end", "[sistema] Interface Raiz Educação v2.0 — pronta\n")

    # ─────────────────────────────────────────────────────────────────
    #  LÓGICA DE UI
    # ─────────────────────────────────────────────────────────────────

    def _toggle_tema(self):
        modo = ctk.get_appearance_mode()
        novo = "light" if modo == "Dark" else "dark"
        ctk.set_appearance_mode(novo)
        self._btn_tema.configure(text="☀️" if novo == "light" else "🌙")

    def _on_painel(self, *_):
        painel = PAINEIS.get(self.painel_var.get(), {})
        self._lbl_admin.configure(text=f"Admin: {painel.get('admin', '')}")
        for tipo in ('origem', 'destino'):
            var = self.email_origem if tipo == 'origem' else self.email_destino
            if var.get():
                self._validar(tipo)

    def _validar(self, tipo):
        var = self.email_origem   if tipo == 'origem'  else self.email_destino
        lbl = self._lbl_v_origem  if tipo == 'origem'  else self._lbl_v_destino
        ent = self._ent_origem    if tipo == 'origem'  else self._ent_destino

        email = var.get().strip()
        if not email:
            lbl.configure(text="", text_color=C["muted"])
            ent.configure(border_color=C["border"])
            return False

        padrao = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(padrao, email):
            lbl.configure(text="❌ Formato inválido", text_color=C["error"])
            ent.configure(border_color=C["error"])
            return False

        dominio = email.split('@')[1]
        painel = PAINEIS.get(self.painel_var.get(), {})

        if dominio in painel.get('dominios', []):
            lbl.configure(text="✅ Domínio válido", text_color=C["success"])
            ent.configure(border_color=C["success"])
            return True

        lbl.configure(text="⚠️ Domínio fora deste painel", text_color=C["warning"])
        ent.configure(border_color=C["warning"])
        return False

    def _validar_campos(self):
        orig = self.email_origem.get().strip()
        dest = self.email_destino.get().strip()
        if not orig or not dest:
            _alertar("Campos obrigatórios", "Preencha os dois e-mails antes de prosseguir.")
            return False
        if orig == dest:
            _alertar("E-mails iguais", "Os e-mails de origem e destino não podem ser idênticos.")
            return False
        return True

    def _set_status(self, texto, cor):
        self._lbl_status_hdr.configure(text=texto, text_color=cor)

    def _log(self, msg):
        self._q_log.put(msg)

    def _limpar_log(self):
        self._log_box.delete("1.0", "end")

    def _tick(self):
        """Drena filas a cada 100 ms — sempre na thread principal."""
        try:
            while True:
                msg = self._q_log.get_nowait()
                ts = datetime.now().strftime("%H:%M:%S")
                self._log_box.insert("end", f"[{ts}] {msg}\n")
                self._log_box.see("end")
        except queue.Empty:
            pass

        try:
            while True:
                d = self._q_prog.get_nowait()
                self._lbl_progresso.configure(text=d.get('msg', ''))
                self._progress_bar.set(d.get('pct', 0) / 100)
                self._lbl_total.configure(text=str(d.get('total', 0)))
                self._lbl_sucesso.configure(text=str(d.get('ok', 0)))
                self._lbl_erro.configure(text=str(d.get('err', 0)))
        except queue.Empty:
            pass

        self.after(100, self._tick)

    # ─────────────────────────────────────────────────────────────────
    #  AÇÕES (rodam em thread separada)
    # ─────────────────────────────────────────────────────────────────

    def _testar_conexao(self):
        if not self._validar_campos():
            return
        self._btn_testar.configure(state="disabled", text="⏳  Testando...")
        self._set_status("● Testando...", C["warning"])
        self._log("🔍 Testando conexão com as duas contas...")

        def run():
            try:
                painel = PAINEIS[self.painel_var.get()]
                cred_path = os.path.join(os.path.dirname(__file__), painel['arquivo'])

                for label, email in [("Origem", self.email_origem.get()), ("Destino", self.email_destino.get())]:
                    cred = service_account.Credentials.from_service_account_file(
                        cred_path, scopes=SCOPES, subject=email,
                    )
                    build('drive', 'v3', credentials=cred).about().get(fields="user").execute()
                    self._log(f"✅ {label} OK: {email}")

                self._log("✅ Conexão verificada — pode iniciar a migração")
                self.after(0, self._on_teste_ok)

            except Exception as e:
                self._log(f"❌ Falha: {e}")
                self.after(0, self._on_teste_erro)

        threading.Thread(target=run, daemon=True).start()

    def _on_teste_ok(self):
        self._btn_testar.configure(state="normal", text="🔍  Testar Conexão")
        self._btn_migrar.configure(state="normal")
        self._set_status("● Pronto para migrar", C["success"])

    def _on_teste_erro(self):
        self._btn_testar.configure(state="normal", text="🔍  Testar Conexão")
        self._set_status("● Erro de conexão", C["error"])

    def _listar_arquivos(self):
        if not self._validar_campos():
            return
        self._btn_listar.configure(state="disabled", text="⏳  Listando...")
        self._log("📁 Listando arquivos da conta de origem...")

        def run():
            try:
                painel = PAINEIS[self.painel_var.get()]
                cred_path = os.path.join(os.path.dirname(__file__), painel['arquivo'])
                cred = service_account.Credentials.from_service_account_file(
                    cred_path, scopes=SCOPES, subject=self.email_origem.get(),
                )
                svc = build('drive', 'v3', credentials=cred)

                arquivos, token = [], None
                while True:
                    resp = svc.files().list(
                        q="trashed=false", spaces='drive',
                        fields='nextPageToken, files(id, name, mimeType, size)',
                        pageSize=100, pageToken=token,
                    ).execute()
                    arquivos.extend(resp.get('files', []))
                    token = resp.get('nextPageToken')
                    if not token:
                        break

                self._log(f"📦 {len(arquivos)} arquivo(s) encontrado(s):")
                for arq in arquivos[:12]:
                    icone = "📁" if 'folder' in arq.get('mimeType', '') else "📄"
                    self._log(f"   {icone} {arq['name']}")
                if len(arquivos) > 12:
                    self._log(f"   … e mais {len(arquivos) - 12} arquivo(s)")

            except Exception as e:
                self._log(f"❌ Erro ao listar: {e}")
            finally:
                self.after(0, lambda: self._btn_listar.configure(
                    state="normal", text="📋  Listar Arquivos",
                ))

        threading.Thread(target=run, daemon=True).start()

    def _iniciar_migracao(self):
        if not self._validar_campos():
            return

        msg = (
            f"Confirma a migração?\n\n"
            f"Origem:  {self.email_origem.get()}\n"
            f"Destino: {self.email_destino.get()}"
        )
        if self.desativar_var.get():
            msg += "\n\n⚠️ A conta de origem será SUSPENSA após a migração."
        if self.dry_run_var.get():
            msg += "\n\n🧪 MODO SIMULAÇÃO — nenhuma alteração real será feita."

        if not _confirmar("Confirmar Migração", msg):
            return

        self._em_andamento = True
        self._btn_migrar.configure(state="disabled")
        self._btn_cancelar.configure(state="normal")
        self._set_status("● Migrando...", C["primary"])
        self._progress_bar.configure(progress_color=C["primary"])

        threading.Thread(target=self._run_migracao, daemon=True).start()

    def _run_migracao(self):
        try:
            painel   = PAINEIS[self.painel_var.get()]
            cred_path = os.path.join(os.path.dirname(__file__), painel['arquivo'])

            self._log("🔐 Autenticando...")
            cred_o = service_account.Credentials.from_service_account_file(
                cred_path, scopes=SCOPES, subject=self.email_origem.get(),
            )
            cred_d = service_account.Credentials.from_service_account_file(
                cred_path, scopes=SCOPES, subject=self.email_destino.get(),
            )
            svc_o = build('drive', 'v3', credentials=cred_o)
            svc_d = build('drive', 'v3', credentials=cred_d)

            self._log("📋 Listando arquivos...")
            arquivos, token = [], None
            while True:
                resp = svc_o.files().list(
                    q="trashed=false", spaces='drive',
                    fields='nextPageToken, files(id, name, mimeType)',
                    pageSize=100, pageToken=token,
                ).execute()
                arquivos.extend(resp.get('files', []))
                token = resp.get('nextPageToken')
                if not token:
                    break

            total = len(arquivos)
            ok = err = 0
            self._log(f"📦 {total} arquivo(s) a migrar...")

            for i, arq in enumerate(arquivos, 1):
                if not self._em_andamento:
                    self._log("⚠️ Migração cancelada pelo usuário")
                    break

                self._q_prog.put({
                    'msg': arq['name'], 'pct': (i / total) * 100,
                    'total': total, 'ok': ok, 'err': err,
                })

                if self.dry_run_var.get():
                    self._log(f"[SIM] {arq['name']}")
                    ok += 1
                    continue

                try:
                    svc_d.files().copy(
                        fileId=arq['id'], body={'name': arq['name']},
                    ).execute()
                    ok += 1
                    self._log(f"✅ {arq['name']}")
                except Exception as e:
                    err += 1
                    self._log(f"❌ {arq['name']}: {e}")

            # Suspender conta de origem
            if self.desativar_var.get() and not self.dry_run_var.get() and ok > 0:
                self._log("🔒 Suspendendo conta de origem...")
                try:
                    cred_a = service_account.Credentials.from_service_account_file(
                        cred_path, scopes=SCOPES, subject=painel['admin'],
                    )
                    svc_a = build('admin', 'directory_v1', credentials=cred_a)
                    svc_a.users().update(
                        userKey=self.email_origem.get(), body={'suspended': True},
                    ).execute()
                    self._log("✅ Conta de origem suspensa")
                except Exception as e:
                    self._log(f"❌ Erro ao suspender: {e}")

            # Finalizar
            self._log("─" * 44)
            self._log(f"✅ CONCLUÍDO — Total: {total}  Sucesso: {ok}  Erro: {err}")
            self._q_prog.put({'msg': 'Concluído!', 'pct': 100, 'total': total, 'ok': ok, 'err': err})

            self.after(0, lambda: self._finalizar_migracao(total, ok, err, sucesso=True))

        except Exception as e:
            self._log(f"❌ Erro crítico: {e}")
            self.after(0, lambda: self._finalizar_migracao(0, 0, 0, sucesso=False))

    def _finalizar_migracao(self, total, ok, err, sucesso):
        self._em_andamento = False
        self._btn_migrar.configure(state="normal")
        self._btn_cancelar.configure(state="disabled")

        if sucesso:
            self._set_status("● Concluído", C["success"])
            self._progress_bar.configure(progress_color=C["success"])
            _notificar(
                "Migração Concluída",
                f"Transferência finalizada com sucesso!\n\nTotal: {total}\nSucesso: {ok}\nErro: {err}",
                sucesso=True,
            )
        else:
            self._set_status("● Erro", C["error"])

    def _cancelar_migracao(self):
        if _confirmar("Cancelar", "Deseja interromper a migração em andamento?"):
            self._em_andamento = False
            self._log("⚠️ Cancelamento solicitado...")
            self._set_status("● Cancelado", C["warning"])

    def _abrir_relatorios(self):
        os.startfile(os.path.dirname(__file__))


# ─── Entrada ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    MigradorRaiz().mainloop()

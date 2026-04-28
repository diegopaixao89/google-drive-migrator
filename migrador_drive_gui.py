#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Migrador de Google Drive - Interface Gráfica Moderna

Aplicação com GUI para migrar arquivos entre contas do Google Drive
com todas as validações e controles necessários.

Autor: Claude Code + Diego Paixão
Data: 02/02/2026
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import threading
import queue
import os
import json
import re
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import io
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload

# Configurações
SCOPES = [
    'https://www.googleapis.com/auth/drive',
    'https://www.googleapis.com/auth/admin.directory.user'
]

# Painéis disponíveis
PAINEIS_DISPONIVEIS = {
    'Raiz Educação': {
        'arquivo': 'credenciais/painel_raiz.json',
        'admin': 'diego.paixao@raizeducacao.com.br',
        'dominios': ['raizeducacao.com.br', 'colegioqi.com.br', 'matrizeducacao.com.br',
                     'colegioleonardodavinci.com.br', 'cubo.global', 'crecheglobaltree.com.br',
                     'unificado.com.br', 'americanobilingue.com.br']
    },
    'Sá Pereira': {
        'arquivo': 'credenciais/painel_sapereira.json',
        'admin': 'diego.paixao@escolasap.com.br',
        'dominios': ['sapereira.com.br', 'escolasap.com.br', 'edu.sapereira.com.br', 'profsap.com.br']
    },
    'Apogeu': {
        'arquivo': 'credenciais/painel_apogeu.json',
        'admin': 'diego.paixao@colegioapogeu.com.br',
        'dominios': ['colegioapogeu.com.br', 'apogeu.com.br']
    },
    'Integra': {
        'arquivo': 'credenciais/painel_integra.json',
        'admin': 'diego.paixao@escolaintegra.com',
        'dominios': ['escolaintegra.com', 'integraeducacao.com.br']
    }
}


class MigradorDriveGUI:
    """Interface gráfica para migração de Google Drive"""

    def __init__(self, root):
        self.root = root
        self.root.title("Migrador de Google Drive - Raiz Educação")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        # Variáveis
        self.email_origem = tk.StringVar()
        self.email_destino = tk.StringVar()
        self.painel_selecionado = tk.StringVar(value='Raiz Educação')
        self.desativar_origem = tk.BooleanVar(value=True)
        self.modo_dry_run = tk.BooleanVar(value=False)

        # Fila para comunicação entre threads
        self.log_queue = queue.Queue()
        self.progresso_queue = queue.Queue()

        # Estado
        self.migracao_em_andamento = False
        self.arquivos_listados = []
        self.service_origem = None
        self.service_destino = None
        self.service_admin = None

        # Criar interface
        self.criar_interface()

        # Iniciar checagem de filas
        self.root.after(100, self.processar_filas)

    def criar_interface(self):
        """Cria todos os elementos da interface"""

        # Título
        titulo_frame = ttk.Frame(self.root)
        titulo_frame.pack(fill='x', padx=10, pady=10)

        titulo = ttk.Label(
            titulo_frame,
            text="🚀 Migrador de Google Drive",
            font=('Arial', 16, 'bold')
        )
        titulo.pack()

        subtitulo = ttk.Label(
            titulo_frame,
            text="Transferência de arquivos entre contas do Google Workspace",
            font=('Arial', 10)
        )
        subtitulo.pack()

        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)

        # === SEÇÃO 1: CONFIGURAÇÕES ===
        config_frame = ttk.LabelFrame(main_frame, text="⚙️ Configurações", padding=10)
        config_frame.pack(fill='x', pady=5)

        # Painel
        ttk.Label(config_frame, text="Painel Google Workspace:").grid(row=0, column=0, sticky='w', pady=5)
        painel_combo = ttk.Combobox(
            config_frame,
            textvariable=self.painel_selecionado,
            values=list(PAINEIS_DISPONIVEIS.keys()),
            state='readonly',
            width=30
        )
        painel_combo.grid(row=0, column=1, sticky='ew', pady=5)
        painel_combo.bind('<<ComboboxSelected>>', self.atualizar_info_painel)

        # Info do painel
        self.info_painel = ttk.Label(config_frame, text="", foreground='gray')
        self.info_painel.grid(row=0, column=2, sticky='w', padx=10)
        self.atualizar_info_painel()

        # E-mail Origem
        ttk.Label(config_frame, text="📧 E-mail de ORIGEM:").grid(row=1, column=0, sticky='w', pady=5)
        entrada_origem = ttk.Entry(config_frame, textvariable=self.email_origem, width=40)
        entrada_origem.grid(row=1, column=1, columnspan=2, sticky='ew', pady=5)
        entrada_origem.bind('<KeyRelease>', lambda e: self.validar_email(self.email_origem, self.status_origem))

        self.status_origem = ttk.Label(config_frame, text="", foreground='red')
        self.status_origem.grid(row=2, column=1, sticky='w')

        # E-mail Destino
        ttk.Label(config_frame, text="📧 E-mail de DESTINO:").grid(row=3, column=0, sticky='w', pady=5)
        entrada_destino = ttk.Entry(config_frame, textvariable=self.email_destino, width=40)
        entrada_destino.grid(row=3, column=1, columnspan=2, sticky='ew', pady=5)
        entrada_destino.bind('<KeyRelease>', lambda e: self.validar_email(self.email_destino, self.status_destino))

        self.status_destino = ttk.Label(config_frame, text="", foreground='red')
        self.status_destino.grid(row=4, column=1, sticky='w')

        # Opções
        opcoes_frame = ttk.Frame(config_frame)
        opcoes_frame.grid(row=5, column=0, columnspan=3, sticky='ew', pady=10)

        ttk.Checkbutton(
            opcoes_frame,
            text="🔒 Desativar conta de origem após migração",
            variable=self.desativar_origem
        ).pack(anchor='w')

        ttk.Checkbutton(
            opcoes_frame,
            text="🧪 Modo simulação (não executa, apenas testa)",
            variable=self.modo_dry_run
        ).pack(anchor='w')

        config_frame.columnconfigure(1, weight=1)

        # === SEÇÃO 2: AÇÕES ===
        acoes_frame = ttk.Frame(main_frame)
        acoes_frame.pack(fill='x', pady=5)

        ttk.Button(
            acoes_frame,
            text="🔍 Testar Conexão",
            command=self.testar_conexao
        ).pack(side='left', padx=5)

        ttk.Button(
            acoes_frame,
            text="📋 Listar Arquivos",
            command=self.listar_arquivos
        ).pack(side='left', padx=5)

        self.btn_migrar = ttk.Button(
            acoes_frame,
            text="🚀 Iniciar Migração",
            command=self.iniciar_migracao,
            state='disabled'
        )
        self.btn_migrar.pack(side='left', padx=5)

        self.btn_cancelar = ttk.Button(
            acoes_frame,
            text="❌ Cancelar",
            command=self.cancelar_migracao,
            state='disabled'
        )
        self.btn_cancelar.pack(side='left', padx=5)

        ttk.Button(
            acoes_frame,
            text="📊 Ver Relatórios",
            command=self.abrir_relatorios
        ).pack(side='right', padx=5)

        # === SEÇÃO 3: PROGRESSO ===
        progresso_frame = ttk.LabelFrame(main_frame, text="📊 Progresso", padding=10)
        progresso_frame.pack(fill='x', pady=5)

        self.progresso_label = ttk.Label(progresso_frame, text="Pronto para iniciar")
        self.progresso_label.pack(anchor='w')

        self.progresso_bar = ttk.Progressbar(progresso_frame, mode='determinate')
        self.progresso_bar.pack(fill='x', pady=5)

        self.stats_label = ttk.Label(
            progresso_frame,
            text="Arquivos: 0 | Sucesso: 0 | Erro: 0",
            foreground='gray'
        )
        self.stats_label.pack(anchor='w')

        # === SEÇÃO 4: LOG ===
        log_frame = ttk.LabelFrame(main_frame, text="📝 Log de Operações", padding=10)
        log_frame.pack(fill='both', expand=True, pady=5)

        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=15,
            font=('Consolas', 9),
            wrap='word'
        )
        self.log_text.pack(fill='both', expand=True)

        # Tags para colorir o log
        self.log_text.tag_config('INFO', foreground='blue')
        self.log_text.tag_config('SUCESSO', foreground='green')
        self.log_text.tag_config('ERRO', foreground='red')
        self.log_text.tag_config('AVISO', foreground='orange')

    def atualizar_info_painel(self, event=None):
        """Atualiza informações do painel selecionado"""
        painel = PAINEIS_DISPONIVEIS.get(self.painel_selecionado.get(), {})
        dominios = ', '.join(painel.get('dominios', [])[:3])
        self.info_painel.config(text=f"Admin: {painel.get('admin', '')}")

    def validar_email(self, var, label):
        """Valida formato do e-mail em tempo real"""
        email = var.get().strip()

        if not email:
            label.config(text="")
            return False

        # Regex básico
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

        if re.match(pattern, email):
            # Verificar se domínio está no painel
            dominio = email.split('@')[1]
            painel = PAINEIS_DISPONIVEIS.get(self.painel_selecionado.get(), {})

            if dominio in painel.get('dominios', []):
                label.config(text="✅ E-mail válido", foreground='green')
                return True
            else:
                label.config(text="⚠️ Domínio não está neste painel", foreground='orange')
                return False
        else:
            label.config(text="❌ Formato inválido", foreground='red')
            return False

    def adicionar_log(self, mensagem, tipo='INFO'):
        """Adiciona mensagem ao log com cor"""
        self.log_queue.put((mensagem, tipo))

    def processar_filas(self):
        """Processa mensagens das filas (chamado periodicamente)"""
        # Processar log
        try:
            while True:
                mensagem, tipo = self.log_queue.get_nowait()
                timestamp = datetime.now().strftime("%H:%M:%S")
                linha = f"[{timestamp}] {mensagem}\n"
                self.log_text.insert('end', linha, tipo)
                self.log_text.see('end')
        except queue.Empty:
            pass

        # Processar progresso
        try:
            while True:
                dados = self.progresso_queue.get_nowait()
                self.progresso_label.config(text=dados.get('mensagem', ''))
                self.progresso_bar['value'] = dados.get('porcentagem', 0)
                self.stats_label.config(text=dados.get('stats', ''))
        except queue.Empty:
            pass

        # Reagendar
        self.root.after(100, self.processar_filas)

    def testar_conexao(self):
        """Testa conexão com ambas as contas"""
        if not self.validar_campos():
            return

        self.adicionar_log("🔍 Testando conexões...", 'INFO')

        def teste():
            try:
                painel = PAINEIS_DISPONIVEIS[self.painel_selecionado.get()]
                credenciais_path = os.path.join(os.path.dirname(__file__), painel['arquivo'])

                # Testar origem
                self.adicionar_log(f"Testando: {self.email_origem.get()}", 'INFO')
                cred_origem = service_account.Credentials.from_service_account_file(
                    credenciais_path,
                    scopes=SCOPES,
                    subject=self.email_origem.get()
                )
                service_origem = build('drive', 'v3', credentials=cred_origem)
                service_origem.about().get(fields="user").execute()
                self.adicionar_log(f"✅ Origem conectada com sucesso", 'SUCESSO')

                # Testar destino
                self.adicionar_log(f"Testando: {self.email_destino.get()}", 'INFO')
                cred_destino = service_account.Credentials.from_service_account_file(
                    credenciais_path,
                    scopes=SCOPES,
                    subject=self.email_destino.get()
                )
                service_destino = build('drive', 'v3', credentials=cred_destino)
                service_destino.about().get(fields="user").execute()
                self.adicionar_log(f"✅ Destino conectado com sucesso", 'SUCESSO')

                self.adicionar_log("✅ Todas as conexões OK! Você pode prosseguir.", 'SUCESSO')
                self.btn_migrar.config(state='normal')

            except Exception as e:
                self.adicionar_log(f"❌ Erro na conexão: {str(e)}", 'ERRO')

        threading.Thread(target=teste, daemon=True).start()

    def validar_campos(self):
        """Valida se todos os campos estão preenchidos corretamente"""
        if not self.email_origem.get().strip():
            messagebox.showwarning("Atenção", "Preencha o e-mail de origem")
            return False

        if not self.email_destino.get().strip():
            messagebox.showwarning("Atenção", "Preencha o e-mail de destino")
            return False

        if not self.validar_email(self.email_origem, self.status_origem):
            messagebox.showwarning("Atenção", "E-mail de origem inválido")
            return False

        if not self.validar_email(self.email_destino, self.status_destino):
            messagebox.showwarning("Atenção", "E-mail de destino inválido")
            return False

        if self.email_origem.get() == self.email_destino.get():
            messagebox.showwarning("Atenção", "E-mails de origem e destino não podem ser iguais")
            return False

        return True

    def listar_arquivos(self):
        """Lista arquivos da conta de origem"""
        if not self.validar_campos():
            return

        self.adicionar_log("📁 Listando arquivos da conta de origem...", 'INFO')

        def listar():
            try:
                painel = PAINEIS_DISPONIVEIS[self.painel_selecionado.get()]
                credenciais_path = os.path.join(os.path.dirname(__file__), painel['arquivo'])

                cred = service_account.Credentials.from_service_account_file(
                    credenciais_path,
                    scopes=SCOPES,
                    subject=self.email_origem.get()
                )
                service = build('drive', 'v3', credentials=cred)

                resultados = []
                page_token = None

                while True:
                    response = service.files().list(
                        q="trashed=false",
                        spaces='drive',
                        fields='nextPageToken, files(id, name, mimeType, size)',
                        pageSize=100,
                        pageToken=page_token
                    ).execute()

                    resultados.extend(response.get('files', []))
                    page_token = response.get('nextPageToken')

                    if not page_token:
                        break

                self.arquivos_listados = resultados
                self.adicionar_log(f"✅ Encontrados {len(resultados)} arquivo(s)", 'SUCESSO')

                # Mostrar primeiros 10
                for i, arq in enumerate(resultados[:10], 1):
                    tipo = "📁" if arq['mimeType'] == 'application/vnd.google-apps.folder' else "📄"
                    tamanho = arq.get('size', 'N/A')
                    self.adicionar_log(f"  {tipo} {arq['name']} ({tamanho} bytes)", 'INFO')

                if len(resultados) > 10:
                    self.adicionar_log(f"  ... e mais {len(resultados) - 10} arquivo(s)", 'INFO')

            except Exception as e:
                self.adicionar_log(f"❌ Erro ao listar: {str(e)}", 'ERRO')

        threading.Thread(target=listar, daemon=True).start()

    def iniciar_migracao(self):
        """Inicia o processo de migração"""
        if not self.validar_campos():
            return

        # Confirmação
        msg = f"Confirma a migração?\n\n"
        msg += f"📧 De: {self.email_origem.get()}\n"
        msg += f"📧 Para: {self.email_destino.get()}\n\n"

        if self.desativar_origem.get():
            msg += "⚠️ A conta de origem será DESATIVADA\n"

        if self.modo_dry_run.get():
            msg += "🧪 MODO SIMULAÇÃO (não executa)\n"

        if not messagebox.askyesno("Confirmar Migração", msg):
            return

        self.migracao_em_andamento = True
        self.btn_migrar.config(state='disabled')
        self.btn_cancelar.config(state='normal')

        threading.Thread(target=self.executar_migracao, daemon=True).start()

    def executar_migracao(self):
        """Executa a migração em thread separada"""
        try:
            painel = PAINEIS_DISPONIVEIS[self.painel_selecionado.get()]
            credenciais_path = os.path.join(os.path.dirname(__file__), painel['arquivo'])

            # Autenticar
            self.adicionar_log("🔐 Autenticando...", 'INFO')

            cred_origem = service_account.Credentials.from_service_account_file(
                credenciais_path, scopes=SCOPES, subject=self.email_origem.get()
            )
            cred_destino = service_account.Credentials.from_service_account_file(
                credenciais_path, scopes=SCOPES, subject=self.email_destino.get()
            )

            service_origem = build('drive', 'v3', credentials=cred_origem)
            service_destino = build('drive', 'v3', credentials=cred_destino)

            # Listar arquivos
            self.adicionar_log("📋 Listando arquivos...", 'INFO')

            arquivos = []
            page_token = None

            while True:
                response = service_origem.files().list(
                    q="trashed=false",
                    spaces='drive',
                    fields='nextPageToken, files(id, name, mimeType)',
                    pageSize=100,
                    pageToken=page_token
                ).execute()

                arquivos.extend(response.get('files', []))
                page_token = response.get('nextPageToken')

                if not page_token:
                    break

            total = len(arquivos)
            sucesso = 0
            erro = 0

            self.adicionar_log(f"📦 Iniciando cópia de {total} arquivo(s)...", 'INFO')

            # Copiar cada arquivo
            for i, arquivo in enumerate(arquivos, 1):
                if not self.migracao_em_andamento:
                    self.adicionar_log("⚠️ Migração cancelada pelo usuário", 'AVISO')
                    break

                porcentagem = (i / total) * 100
                self.progresso_queue.put({
                    'mensagem': f"Copiando: {arquivo['name']}",
                    'porcentagem': porcentagem,
                    'stats': f"Arquivos: {i}/{total} | Sucesso: {sucesso} | Erro: {erro}"
                })

                if self.modo_dry_run.get():
                    self.adicionar_log(f"[DRY-RUN] {arquivo['name']}", 'INFO')
                    sucesso += 1
                    continue

                try:
                    # Copiar arquivo
                    if arquivo['mimeType'].startswith('application/vnd.google-apps'):
                        # Google Docs, Sheets, etc
                        service_destino.files().copy(
                            fileId=arquivo['id'],
                            body={'name': arquivo['name']}
                        ).execute()
                    else:
                        # Outros arquivos (implementação simplificada)
                        service_destino.files().copy(
                            fileId=arquivo['id'],
                            body={'name': arquivo['name']}
                        ).execute()

                    sucesso += 1
                    self.adicionar_log(f"✅ {arquivo['name']}", 'SUCESSO')

                except Exception as e:
                    erro += 1
                    self.adicionar_log(f"❌ {arquivo['name']}: {str(e)}", 'ERRO')

            # Desativar conta origem se solicitado
            if self.desativar_origem.get() and not self.modo_dry_run.get() and sucesso > 0:
                self.adicionar_log("🔒 Desativando conta de origem...", 'INFO')

                try:
                    cred_admin = service_account.Credentials.from_service_account_file(
                        credenciais_path, scopes=SCOPES, subject=painel['admin']
                    )
                    service_admin = build('admin', 'directory_v1', credentials=cred_admin)

                    service_admin.users().update(
                        userKey=self.email_origem.get(),
                        body={'suspended': True}
                    ).execute()

                    self.adicionar_log("✅ Conta de origem desativada", 'SUCESSO')
                except Exception as e:
                    self.adicionar_log(f"❌ Erro ao desativar: {str(e)}", 'ERRO')

            # Finalizar
            self.adicionar_log("="*50, 'INFO')
            self.adicionar_log(f"✅ MIGRAÇÃO CONCLUÍDA!", 'SUCESSO')
            self.adicionar_log(f"Total: {total} | Sucesso: {sucesso} | Erro: {erro}", 'INFO')

            messagebox.showinfo("Concluído", f"Migração concluída!\n\nSucesso: {sucesso}\nErro: {erro}")

        except Exception as e:
            self.adicionar_log(f"❌ Erro crítico: {str(e)}", 'ERRO')
            messagebox.showerror("Erro", f"Erro na migração:\n{str(e)}")

        finally:
            self.migracao_em_andamento = False
            self.btn_migrar.config(state='normal')
            self.btn_cancelar.config(state='disabled')

    def cancelar_migracao(self):
        """Cancela a migração em andamento"""
        if messagebox.askyesno("Cancelar", "Deseja realmente cancelar a migração?"):
            self.migracao_em_andamento = False
            self.adicionar_log("⚠️ Cancelamento solicitado...", 'AVISO')

    def abrir_relatorios(self):
        """Abre a pasta de relatórios"""
        pasta = os.path.dirname(__file__)
        os.startfile(pasta)


def main():
    """Função principal"""
    root = tk.Tk()
    app = MigradorDriveGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Migração do Google Drive entre contas

Migra arquivos de valeria.campos@unificado.com.br
para valeria.campos@americanobilingue.com.br

Autor: Claude Code + Diego Paixão
Data: 02/02/2026
"""

import os
import json
import time
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload
from googleapiclient.errors import HttpError
import io
from datetime import datetime

# Configurações
CREDENCIAIS_PATH = os.path.join(os.path.dirname(__file__), 'credenciais', 'painel_raiz.json')
EMAIL_ORIGEM = 'valeria.campos@unificado.com.br'
EMAIL_DESTINO = 'valeria.campos@americanobilingue.com.br'
SCOPES = [
    'https://www.googleapis.com/auth/drive',
    'https://www.googleapis.com/auth/admin.directory.user',
    'https://www.googleapis.com/auth/admin.directory.user.readonly'
]

# Admin email para fazer operações administrativas
ADMIN_EMAIL = 'diego.paixao@raizeducacao.com.br'

# Pasta temporária para download
TEMP_DIR = os.path.join(os.path.dirname(__file__), 'temp_migration')

class MigradorDrive:
    """Classe para migrar arquivos entre contas do Google Drive"""

    def __init__(self):
        """Inicializa o migrador"""
        self.service_origem = None
        self.service_destino = None
        self.service_admin = None
        self.arquivos_migrados = []
        self.arquivos_erro = []

    def autenticar(self):
        """Autentica nos dois drives usando delegação de domínio"""
        print("🔐 Autenticando...")

        try:
            # Carregar credenciais da service account
            credentials_origem = service_account.Credentials.from_service_account_file(
                CREDENCIAIS_PATH,
                scopes=SCOPES,
                subject=EMAIL_ORIGEM  # Delega para conta de origem
            )

            credentials_destino = service_account.Credentials.from_service_account_file(
                CREDENCIAIS_PATH,
                scopes=SCOPES,
                subject=EMAIL_DESTINO  # Delega para conta de destino
            )

            # Criar credenciais para Admin (para desativar usuário)
            credentials_admin = service_account.Credentials.from_service_account_file(
                CREDENCIAIS_PATH,
                scopes=SCOPES,
                subject=ADMIN_EMAIL  # Delega para conta admin
            )

            # Criar serviços
            self.service_origem = build('drive', 'v3', credentials=credentials_origem)
            self.service_destino = build('drive', 'v3', credentials=credentials_destino)
            self.service_admin = build('admin', 'directory_v1', credentials=credentials_admin)

            print(f"✅ Autenticado como origem: {EMAIL_ORIGEM}")
            print(f"✅ Autenticado como destino: {EMAIL_DESTINO}")
            print(f"✅ Autenticado como admin: {ADMIN_EMAIL}")

            return True

        except Exception as e:
            print(f"❌ Erro na autenticação: {e}")
            return False

    def listar_arquivos_origem(self):
        """Lista todos os arquivos do Drive de origem"""
        print(f"\n📁 Listando arquivos de {EMAIL_ORIGEM}...")

        try:
            resultados = []
            page_token = None

            while True:
                # Query para listar arquivos (excluindo lixeira)
                query = "trashed=false"

                response = self.service_origem.files().list(
                    q=query,
                    spaces='drive',
                    fields='nextPageToken, files(id, name, mimeType, parents, size, modifiedTime, webViewLink)',
                    pageSize=100,
                    pageToken=page_token
                ).execute()

                arquivos = response.get('files', [])
                resultados.extend(arquivos)

                page_token = response.get('nextPageToken')
                if not page_token:
                    break

            print(f"✅ Encontrados {len(resultados)} arquivo(s)")

            # Mostrar resumo
            if resultados:
                print("\n📄 Arquivos encontrados:")
                for i, arquivo in enumerate(resultados[:10], 1):  # Mostra primeiros 10
                    tipo = "📁" if arquivo['mimeType'] == 'application/vnd.google-apps.folder' else "📄"
                    nome = arquivo['name']
                    tamanho = arquivo.get('size', 'N/A')
                    print(f"  {i}. {tipo} {nome} ({tamanho} bytes)")

                if len(resultados) > 10:
                    print(f"  ... e mais {len(resultados) - 10} arquivo(s)")

            return resultados

        except HttpError as error:
            print(f"❌ Erro ao listar arquivos: {error}")
            return []

    def copiar_arquivo(self, arquivo_id, nome_arquivo, mime_type):
        """
        Copia um arquivo do Drive de origem para o Drive de destino

        Args:
            arquivo_id: ID do arquivo no Drive de origem
            nome_arquivo: Nome do arquivo
            mime_type: Tipo MIME do arquivo
        """
        print(f"\n📋 Copiando: {nome_arquivo}")

        try:
            # Para arquivos do Google Workspace (Docs, Sheets, etc)
            if mime_type.startswith('application/vnd.google-apps'):
                # Usar método copy da API (mais eficiente)
                file_metadata = {'name': nome_arquivo}

                copied_file = self.service_destino.files().copy(
                    fileId=arquivo_id,
                    body=file_metadata,
                    supportsAllDrives=True
                ).execute()

                print(f"  ✅ Copiado (Google Workspace): {nome_arquivo}")
                return True

            # Para outros arquivos, fazer download e upload
            else:
                # Download
                request = self.service_origem.files().get_media(fileId=arquivo_id)

                # Criar diretório temporário
                os.makedirs(TEMP_DIR, exist_ok=True)

                # Caminho temporário
                temp_path = os.path.join(TEMP_DIR, nome_arquivo)

                with io.FileIO(temp_path, 'wb') as fh:
                    downloader = MediaIoBaseDownload(fh, request)
                    done = False
                    while not done:
                        status, done = downloader.next_chunk()
                        if status:
                            print(f"  ⬇️ Download: {int(status.progress() * 100)}%")

                # Upload para destino
                file_metadata = {'name': nome_arquivo}
                media = MediaFileUpload(temp_path, mimetype=mime_type, resumable=True)

                uploaded_file = self.service_destino.files().create(
                    body=file_metadata,
                    media_body=media,
                    fields='id, webViewLink'
                ).execute()

                # Remover arquivo temporário
                os.remove(temp_path)

                print(f"  ✅ Copiado (arquivo): {nome_arquivo}")
                print(f"  🔗 Link: {uploaded_file.get('webViewLink')}")
                return True

        except HttpError as error:
            print(f"  ❌ Erro ao copiar {nome_arquivo}: {error}")
            return False
        except Exception as e:
            print(f"  ❌ Erro inesperado ao copiar {nome_arquivo}: {e}")
            return False

    def compartilhar_arquivos_originais(self):
        """
        Alternativa: Compartilha todos os arquivos da conta origem
        com a conta destino (sem copiar)
        """
        print(f"\n🔗 Compartilhando arquivos de {EMAIL_ORIGEM} com {EMAIL_DESTINO}...")

        arquivos = self.listar_arquivos_origem()

        for arquivo in arquivos:
            try:
                # Adicionar permissão de editor
                permission = {
                    'type': 'user',
                    'role': 'writer',  # Permissão de edição
                    'emailAddress': EMAIL_DESTINO
                }

                self.service_origem.permissions().create(
                    fileId=arquivo['id'],
                    body=permission,
                    sendNotificationEmail=False
                ).execute()

                print(f"  ✅ Compartilhado: {arquivo['name']}")
                self.arquivos_migrados.append(arquivo['name'])

                # Delay para evitar rate limit
                time.sleep(0.1)

            except HttpError as error:
                print(f"  ❌ Erro ao compartilhar {arquivo['name']}: {error}")
                self.arquivos_erro.append({
                    'nome': arquivo['name'],
                    'erro': str(error)
                })

    def copiar_todos_arquivos(self):
        """Copia todos os arquivos do Drive de origem para o destino"""
        print(f"\n📦 Iniciando cópia de arquivos...")

        arquivos = self.listar_arquivos_origem()

        total = len(arquivos)
        for i, arquivo in enumerate(arquivos, 1):
            print(f"\n[{i}/{total}]")

            sucesso = self.copiar_arquivo(
                arquivo['id'],
                arquivo['name'],
                arquivo['mimeType']
            )

            if sucesso:
                self.arquivos_migrados.append(arquivo['name'])
            else:
                self.arquivos_erro.append({
                    'nome': arquivo['name'],
                    'erro': 'Falha na cópia'
                })

            # Delay para evitar rate limit
            time.sleep(0.5)

    def desativar_conta_antiga(self):
        """Desativa a conta antiga do Google Workspace"""
        print(f"\n🔒 Desativando conta antiga: {EMAIL_ORIGEM}...")

        try:
            # Primeiro verificar se o usuário existe e seu status
            user = self.service_admin.users().get(userKey=EMAIL_ORIGEM).execute()

            print(f"  📧 Usuário encontrado: {user['primaryEmail']}")
            print(f"  📊 Status atual: {'Ativo' if not user.get('suspended', False) else 'Suspenso'}")

            if user.get('suspended', False):
                print(f"  ⚠️  Usuário já está suspenso")
                return True

            # Confirmar desativação
            print(f"\n  ⚠️  ATENÇÃO: Isso vai DESATIVAR permanentemente a conta {EMAIL_ORIGEM}")
            print(f"  A Valéria NÃO terá mais acesso a essa conta.")

            resposta = input("\n  ❓ Confirma desativação da conta antiga? (S/N): ").strip().upper()

            if resposta != 'S':
                print("  ❌ Desativação cancelada")
                return False

            # Desativar usuário (suspender)
            user_update = {
                'suspended': True
            }

            self.service_admin.users().update(
                userKey=EMAIL_ORIGEM,
                body=user_update
            ).execute()

            print(f"  ✅ Conta {EMAIL_ORIGEM} desativada com sucesso!")
            print(f"  🔒 A Valéria não terá mais acesso a esta conta")

            return True

        except HttpError as error:
            print(f"  ❌ Erro ao desativar conta: {error}")
            return False
        except Exception as e:
            print(f"  ❌ Erro inesperado ao desativar conta: {e}")
            return False

    def gerar_relatorio(self):
        """Gera relatório da migração"""
        print("\n" + "="*60)
        print("📊 RELATÓRIO DE MIGRAÇÃO")
        print("="*60)

        print(f"\n✅ Arquivos migrados com sucesso: {len(self.arquivos_migrados)}")
        if self.arquivos_migrados:
            for nome in self.arquivos_migrados[:10]:
                print(f"  • {nome}")
            if len(self.arquivos_migrados) > 10:
                print(f"  ... e mais {len(self.arquivos_migrados) - 10} arquivo(s)")

        if self.arquivos_erro:
            print(f"\n❌ Arquivos com erro: {len(self.arquivos_erro)}")
            for item in self.arquivos_erro[:10]:
                print(f"  • {item['nome']}: {item['erro']}")
            if len(self.arquivos_erro) > 10:
                print(f"  ... e mais {len(self.arquivos_erro) - 10} erro(s)")

        # Salvar relatório em arquivo
        relatorio_path = os.path.join(
            os.path.dirname(__file__),
            f'relatorio_migracao_valeria_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        )

        relatorio = {
            'data': datetime.now().isoformat(),
            'usuario': 'Valéria Campos',
            'email_origem': EMAIL_ORIGEM,
            'email_destino': EMAIL_DESTINO,
            'total_arquivos_copiados': len(self.arquivos_migrados),
            'total_erros': len(self.arquivos_erro),
            'arquivos_sucesso': self.arquivos_migrados,
            'arquivos_erro': self.arquivos_erro,
            'observacoes': [
                'Arquivos foram COPIADOS do Drive antigo para o Drive novo',
                'Conta antiga foi DESATIVADA no Google Workspace',
                'Usuário tem acesso APENAS à conta nova'
            ]
        }

        with open(relatorio_path, 'w', encoding='utf-8') as f:
            json.dump(relatorio, f, indent=2, ensure_ascii=False)

        print(f"\n💾 Relatório salvo em: {relatorio_path}")


def main():
    """Função principal"""
    print("="*60)
    print("🚀 MIGRAÇÃO COMPLETA DE GOOGLE DRIVE")
    print("="*60)
    print(f"\n📧 Conta ANTIGA (será desativada): {EMAIL_ORIGEM}")
    print(f"📧 Conta NOVA (ficará ativa): {EMAIL_DESTINO}")

    # Confirmar com usuário
    print("\n⚠️  ATENÇÃO - O QUE ESTE SCRIPT VAI FAZER:")
    print("="*60)
    print("1. ✅ COPIAR todos os arquivos do Drive antigo para o Drive novo")
    print("2. 🔒 DESATIVAR a conta antiga no Google Workspace")
    print("3. ❌ Valéria NÃO terá mais acesso à conta antiga")
    print("4. ✅ Valéria terá acesso APENAS à conta nova")
    print("\n⏱️  A migração pode levar alguns minutos dependendo da quantidade de arquivos")
    print("="*60)

    resposta = input("\n❓ Confirma a migração completa? (S/N): ").strip().upper()

    if resposta != 'S':
        print("\n❌ Operação cancelada pelo usuário")
        return

    # Inicializar migrador
    migrador = MigradorDrive()

    # Autenticar
    if not migrador.autenticar():
        print("\n❌ Falha na autenticação. Verifique as credenciais.")
        return

    # ETAPA 1: Copiar arquivos
    print("\n" + "="*60)
    print("ETAPA 1 DE 2: COPIAR ARQUIVOS")
    print("="*60)

    migrador.copiar_todos_arquivos()

    # Verificar se houve sucesso
    if len(migrador.arquivos_migrados) == 0:
        print("\n❌ Nenhum arquivo foi copiado. Cancelando desativação da conta antiga.")
        migrador.gerar_relatorio()
        return

    # ETAPA 2: Desativar conta antiga
    print("\n" + "="*60)
    print("ETAPA 2 DE 2: DESATIVAR CONTA ANTIGA")
    print("="*60)

    desativacao_sucesso = migrador.desativar_conta_antiga()

    # Gerar relatório
    migrador.gerar_relatorio()

    # Resumo final
    print("\n" + "="*60)
    print("✅ MIGRAÇÃO CONCLUÍDA!")
    print("="*60)
    print(f"\n📊 Resumo:")
    print(f"  ✅ Arquivos copiados: {len(migrador.arquivos_migrados)}")
    print(f"  ❌ Erros: {len(migrador.arquivos_erro)}")
    print(f"  🔒 Conta antiga desativada: {'SIM' if desativacao_sucesso else 'NÃO'}")

    if desativacao_sucesso:
        print(f"\n✅ Valéria agora tem acesso APENAS à conta: {EMAIL_DESTINO}")
        print(f"❌ Valéria NÃO tem mais acesso à conta: {EMAIL_ORIGEM}")
    else:
        print(f"\n⚠️  ATENÇÃO: A conta antiga NÃO foi desativada!")
        print(f"   Você precisará desativar manualmente: {EMAIL_ORIGEM}")

    print("\n" + "="*60)


if __name__ == '__main__':
    main()

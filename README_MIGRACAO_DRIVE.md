# Migração de Google Drive - Valéria Campos

## 📋 Situação

**Coordenadora:** Valéria Campos
**Mudança:** Colégio Unificado (Ramiro) → Colégio Americano
**Função:** Coordenadora (mesma função)

### E-mails
- **Antigo:** valeria.campos@unificado.com.br
- **Novo:** valeria.campos@americanobilingue.com.br

### Solicitação
- Migrar documentos de trabalho do Drive antigo para o Drive novo
- **Valéria terá acesso APENAS à conta nova**
- Conta antiga será desativada (sem acesso)
- Reativar acesso ao Totvs

---

## 🚀 Como Usar o Script de Migração

### Pré-requisitos

1. Credenciais configuradas em `credenciais/painel_raiz.json`
2. Python 3.13+ instalado
3. Bibliotecas instaladas (veja Instalação)

### Instalação

```bash
# Navegar até a pasta do projeto
cd "C:\Users\diego.paixao\Desktop\Automação desativação de acessos claude"

# Instalar dependências (se ainda não instalou)
pip install -r requirements.txt
```

### Executar Migração Completa

```bash
python migrar_drive_valeria.py
```

### ⚠️ O QUE O SCRIPT FAZ

O script executa **2 etapas automaticamente**:

#### ETAPA 1: COPIAR Arquivos
- ✅ Duplica TODOS os arquivos do Drive antigo para o Drive novo
- ✅ Google Docs, Sheets, Slides são copiados instantaneamente
- ✅ Outros arquivos (PDFs, imagens, etc) são baixados e enviados
- ✅ Estrutura de pastas é mantida
- ✅ Arquivos originais NÃO são deletados nesta etapa

#### ETAPA 2: DESATIVAR Conta Antiga
- 🔒 Suspende a conta `valeria.campos@unificado.com.br` no Google Workspace
- ❌ Valéria NÃO terá mais acesso à conta antiga
- ✅ Valéria terá acesso APENAS à conta nova `valeria.campos@americanobilingue.com.br`
- 🛡️ Confirma antes de desativar (pede confirmação extra)

---

## 📊 Relatório

Após a execução, o script gera um relatório JSON com:
- Data e hora da migração
- E-mails de origem e destino
- Lista de arquivos migrados com sucesso
- Lista de erros (se houver)

**Localização:** `relatorio_migracao_valeria_YYYYMMDD_HHMMSS.json`

---

## ⚙️ Configuração Técnica

### Autenticação

O script usa **Service Account com delegação de domínio** (Domain-Wide Delegation).

**Arquivo de credenciais:** `credenciais/painel_raiz.json`

### Permissões Necessárias

- Google Drive API
- Admin SDK API
- Scopes:
  - `https://www.googleapis.com/auth/drive`
  - `https://www.googleapis.com/auth/admin.directory.user`

### Painel Google Workspace

Ambos os e-mails estão no mesmo painel:
- **Painel:** Raiz Educação
- **Admin:** diego.paixao@raizeducacao.com.br
- **Domínios gerenciados:**
  - unificado.com.br
  - americanobilingue.com.br
  - (e outros...)

---

## 🔒 Segurança

- ✅ Usa autenticação segura via Service Account
- ✅ Não requer senha dos usuários
- ✅ Arquivos originais NÃO são deletados
- ✅ Gera log completo de todas as operações
- ✅ Confirmação antes de executar

---

## 🆘 Totvs

### Reativar Acesso ao Totvs

O acesso ao Totvs **não pode ser automatizado** via script, pois:
- Totvs não possui API pública padrão para gestão de usuários
- Requer acesso ao módulo administrativo

### Passos Manuais

1. Acessar o painel administrativo do Totvs
2. Localizar usuário: Valéria Campos
3. Verificar/criar login: `valeria.campos@americanobilingue.com.br`
4. Atribuir perfis e permissões necessários
5. Configurar módulos e acessos

---

## 📞 Suporte

### Logs

O script exibe logs detalhados no console durante a execução:
- 🔐 Autenticação
- 📁 Listagem de arquivos
- 📋 Progresso de cópia
- ✅ Sucessos
- ❌ Erros

### Troubleshooting

#### Erro: "Credenciais inválidas"
**Solução:** Verificar se `credenciais/painel_raiz.json` existe e está correto

#### Erro: "Usuário não encontrado"
**Solução:** Verificar se os e-mails estão corretos e ativos no Google Workspace

#### Erro: "Permissão negada"
**Solução:** Verificar Domain-Wide Delegation no Google Admin Console

#### Erro: "Rate limit exceeded"
**Solução:** O script já tem delays automáticos, aguarde e tente novamente

---

## ✅ Checklist de Execução

### Antes de Executar

- [ ] Confirmar que ambos os e-mails estão ativos
- [ ] Verificar credenciais em `credenciais/painel_raiz.json`
- [ ] **CONFIRMAR COM VALÉRIA** que ela quer migração completa e desativação da conta antiga
- [ ] Informar Valéria que ela NÃO terá mais acesso à conta antiga
- [ ] Fazer backup (opcional, mas recomendado)

### Durante a Execução

- [ ] Acompanhar logs no console
- [ ] Verificar se não há erros críticos
- [ ] Anotar quantidade de arquivos processados

### Após a Execução

- [ ] Revisar relatório JSON gerado
- [ ] Solicitar que Valéria confirme acesso aos arquivos
- [ ] Reativar acesso ao Totvs (processo manual)
- [ ] Documentar resultado

---

## 📝 Notas

- **Tempo estimado:** Depende da quantidade de arquivos (geralmente 5-30 minutos)
- **Internet:** Requer conexão estável durante toda a execução
- **Interrupção:** Se o script for interrompido, pode ser executado novamente sem problemas
- **Google Docs/Sheets/Slides:** São copiados instantaneamente (sem download)
- **Outros arquivos:** São baixados temporariamente e depois enviados
- **⚠️ IMPORTANTE:** A conta antiga será DESATIVADA - Valéria não terá mais acesso
- **Reversível:** Se necessário, a conta antiga pode ser reativada manualmente pelo admin

---

## 🎯 Próximos Passos

1. ⏳ **CONFIRMAR COM VALÉRIA** que ela concorda com a desativação da conta antiga
2. ✅ Executar teste de acesso: `python testar_acesso_valeria.py`
3. ✅ Executar migração completa: `python migrar_drive_valeria.py`
4. ⏳ Reativar acesso ao Totvs (processo manual - coordenar com admin Totvs)
5. ⏳ Confirmar com Valéria que consegue acessar todos os arquivos na conta nova
6. ⏳ Verificar se ela realmente NÃO tem mais acesso à conta antiga

---

**Criado em:** 02/02/2026
**Autor:** Claude Code + Diego Paixão
**Script:** `migrar_drive_valeria.py`

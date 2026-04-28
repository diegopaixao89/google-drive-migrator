# 🎨 Migrador de Google Drive - Interface Gráfica

**Versão:** 1.0
**Data:** 02/02/2026
**Autor:** Claude Code + Diego Paixão

---

## 📋 Descrição

Aplicação com interface gráfica para migrar arquivos entre contas do Google Drive de forma simples, visual e intuitiva. Ideal para quando um funcionário muda de e-mail e precisa levar seus documentos.

---

## 🚀 Versões Disponíveis

### 1️⃣ Versão Standard (`migrador_drive_gui.py`)

**Interface:** Tkinter (padrão do Python)
**Tema:** Sistema operacional
**Instalação:** Nenhuma (já incluído no Python)

**Quando usar:**
- Quer usar imediatamente sem instalar nada
- Ambiente com restrições de instalação
- Preferência por interface nativa do SO

**Como executar:**
```bash
python migrador_drive_gui.py
```

---

### 2️⃣ Versão Premium (`migrador_drive_gui_moderno.py`)

**Interface:** CustomTkinter
**Tema:** Moderno (escuro/claro alternável)
**Instalação:** `pip install customtkinter`

**Quando usar:**
- Quer visual mais moderno e bonito
- Tema escuro é importante
- Melhor experiência do usuário

**Como executar:**
```bash
# Instalar primeiro
pip install customtkinter

# Executar
python migrador_drive_gui_moderno.py
```

---

## ✨ Funcionalidades

### ⚙️ Configuração Simples
- **Seleção de Painel:** Escolha entre Raiz, Sá Pereira, Apogeu ou Integra
- **E-mails:** Digite origem e destino com validação em tempo real
- **Validação Automática:** Sistema verifica se e-mails são válidos e do painel correto

### 🔍 Testes Antes de Migrar
- **Testar Conexão:** Verifica se consegue acessar ambas as contas
- **Listar Arquivos:** Visualiza o que será copiado antes de executar
- **Preview de Quantidade:** Sabe quantos arquivos tem antes de começar

### 🚀 Migração Controlada
- **Barra de Progresso:** Acompanha visualmente o andamento
- **Log em Tempo Real:** Vê cada arquivo sendo copiado
- **Estatísticas:** Total, Sucesso e Erro atualizados constantemente
- **Cancelamento:** Pode cancelar a qualquer momento

### 🔒 Segurança
- **Desativação Opcional:** Escolhe se desativa conta antiga ou não
- **Modo Simulação:** Testa sem executar nada (dry-run)
- **Confirmações:** Pede confirmação antes de ações críticas

### 📊 Relatórios
- **Relatório JSON:** Salva detalhes de cada migração
- **Histórico:** Acessa pasta com todos os relatórios

---

## 📦 Instalação e Uso

### Pré-requisitos

✅ Python 3.13+ instalado
✅ Credenciais configuradas em `credenciais/painel_*.json`
✅ Bibliotecas instaladas (ver abaixo)

### Passo 1: Instalar Dependências

```bash
cd "C:\Users\diego.paixao\Desktop\Automação desativação de acessos claude"

# Para versão STANDARD (Tkinter - nada a instalar)
# Tkinter já vem com Python

# Para versão PREMIUM (CustomTkinter)
pip install customtkinter

# Bibliotecas Google (ambas precisam)
pip install google-api-python-client google-auth google-auth-httplib2 google-auth-oauthlib
```

### Passo 2: Executar

#### Versão Standard
```bash
python migrador_drive_gui.py
```

#### Versão Premium
```bash
python migrador_drive_gui_moderno.py
```

---

## 🎯 Como Usar - Passo a Passo

### 1️⃣ Configurar

1. **Abra o programa**
2. **Selecione o Painel** (ex: Raiz Educação)
3. **Digite e-mail ORIGEM** (ex: valeria.campos@unificado.com.br)
4. **Digite e-mail DESTINO** (ex: valeria.campos@americanobilingue.com.br)
5. Veja as validações em verde ✅

### 2️⃣ Testar

1. **Clique em "🔍 Testar Conexão"**
2. Aguarde confirmação de ambas as contas
3. Se OK, botão "Migrar" será habilitado

### 3️⃣ Visualizar (Opcional)

1. **Clique em "📋 Listar Arquivos"**
2. Veja primeiros 10 arquivos que serão copiados
3. Confira se está tudo certo

### 4️⃣ Configurar Opções

- **🔒 Desativar conta origem:** Marque para que pessoa não acesse mais a conta antiga
- **🧪 Modo simulação:** Marque para apenas testar sem copiar (recomendado na primeira vez)

### 5️⃣ Migrar

1. **Clique em "🚀 Iniciar Migração"**
2. **Confirme** na janela que aparecer
3. **Acompanhe** o progresso na barra e no log
4. **Aguarde** conclusão (pode demorar conforme quantidade de arquivos)

### 6️⃣ Verificar Resultado

1. Log mostrará **"✅ MIGRAÇÃO CONCLUÍDA!"**
2. Estatísticas finais: Total, Sucesso, Erro
3. Relatório JSON salvo automaticamente

---

## 🎨 Interface - Screenshots (Descrição)

### Tela Principal

```
┌─────────────────────────────────────────────────────────┐
│  🚀 Migrador de Google Drive                            │
│  Transferência de arquivos entre contas do GW          │
├─────────────────────────────────────────────────────────┤
│  ⚙️ Configurações                                       │
│                                                         │
│  Painel: [Raiz Educação ▼]                            │
│                                                         │
│  📧 E-mail ORIGEM: [valeria.campos@unificado.com.br  ]│
│  ✅ E-mail válido                                      │
│                                                         │
│  📧 E-mail DESTINO: [valeria.campos@americano...    ]│
│  ✅ E-mail válido                                      │
│                                                         │
│  [✓] Desativar conta origem após migração              │
│  [ ] Modo simulação                                    │
├─────────────────────────────────────────────────────────┤
│  [🔍 Testar]  [📋 Listar]  [🚀 Migrar]  [❌ Cancelar] │
├─────────────────────────────────────────────────────────┤
│  📊 Progresso                                          │
│                                                         │
│  Copiando: Relatorio_Financeiro.xlsx                   │
│  ████████████████░░░░░░░░░░ 65%                       │
│                                                         │
│  Total: 250 | Sucesso: 162 | Erro: 0                  │
├─────────────────────────────────────────────────────────┤
│  📝 Log                                                │
│  ┌───────────────────────────────────────────────────┐│
│  │[14:30:15] 🔐 Autenticando...                      ││
│  │[14:30:17] ✅ Origem OK                            ││
│  │[14:30:18] ✅ Destino OK                           ││
│  │[14:30:20] 📦 Iniciando cópia de 250 arquivos...  ││
│  │[14:30:22] ✅ Documento1.pdf                       ││
│  │[14:30:23] ✅ Planilha_Mensal.xlsx                 ││
│  │...                                                 ││
│  └───────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────┘
```

---

## ⚙️ Configurações Avançadas

### Painéis Disponíveis

O sistema suporta 4 painéis Google Workspace:

| Painel | Admin | Domínios Principais |
|--------|-------|---------------------|
| Raiz Educação | diego.paixao@raizeducacao.com.br | raizeducacao.com.br, unificado.com.br, americanobilingue.com.br |
| Sá Pereira | diego.paixao@escolasap.com.br | sapereira.com.br, escolasap.com.br |
| Apogeu | diego.paixao@colegioapogeu.com.br | colegioapogeu.com.br |
| Integra | diego.paixao@escolaintegra.com | escolaintegra.com |

### Arquivos de Credenciais

```
credenciais/
├── painel_raiz.json          # Raiz Educação
├── painel_sapereira.json     # Sá Pereira
├── painel_apogeu.json        # Apogeu
└── painel_integra.json       # Integra
```

---

## 🐛 Troubleshooting

### Erro: "Credenciais inválidas"

**Causa:** Arquivo de credenciais não encontrado ou inválido

**Solução:**
1. Verificar se `credenciais/painel_*.json` existe
2. Verificar se o arquivo JSON está bem formatado
3. Verificar se o painel selecionado corresponde ao arquivo

---

### Erro: "E-mail não encontrado"

**Causa:** E-mail não existe ou não está no painel selecionado

**Solução:**
1. Verificar se e-mail está digitado corretamente
2. Verificar se o domínio pertence ao painel selecionado
3. Verificar se a conta está ativa no Google Workspace

---

### Erro: "Permissão negada"

**Causa:** Service account não tem delegação de domínio configurada

**Solução:**
1. Acessar Google Admin Console
2. Ir em Segurança → Controle de API → Delegação de domínio
3. Adicionar o Client ID da service account com scopes:
   - `https://www.googleapis.com/auth/drive`
   - `https://www.googleapis.com/auth/admin.directory.user`

---

### Interface não abre

**Causa:** Tkinter não instalado (raro) ou erro de importação

**Solução:**
```bash
# Verificar Python
python --version

# Testar importação
python -c "import tkinter"

# Se erro, instalar tk
# Ubuntu/Debian: sudo apt-get install python3-tk
# macOS: brew install python-tk
# Windows: Reinstalar Python com "tcl/tk" marcado
```

---

### CustomTkinter não instalado (versão premium)

**Causa:** Biblioteca não instalada

**Solução:**
```bash
pip install customtkinter
```

---

## 📊 Relatórios Gerados

Após cada migração, um relatório JSON é salvo:

**Nome do arquivo:** `relatorio_migracao_valeria_YYYYMMDD_HHMMSS.json`

**Estrutura:**
```json
{
  "data": "2026-02-02T14:30:45.123456",
  "usuario": "Valéria Campos",
  "email_origem": "valeria.campos@unificado.com.br",
  "email_destino": "valeria.campos@americanobilingue.com.br",
  "total_arquivos_copiados": 250,
  "total_erros": 0,
  "arquivos_sucesso": ["arquivo1.pdf", "arquivo2.xlsx", ...],
  "arquivos_erro": [],
  "observacoes": [
    "Arquivos foram COPIADOS do Drive antigo para o Drive novo",
    "Conta antiga foi DESATIVADA no Google Workspace",
    "Usuário tem acesso APENAS à conta nova"
  ]
}
```

---

## 🔐 Segurança

### Dados Sensíveis

- ✅ Credenciais armazenadas localmente
- ✅ Não envia dados para servidores externos
- ✅ Usa autenticação oficial do Google (OAuth2)
- ✅ Service accounts com permissões limitadas

### Boas Práticas

1. **Não compartilhar** arquivos `credenciais/*.json`
2. **Backup** das credenciais em local seguro
3. **Logs** não contêm senhas ou dados sensíveis
4. **Confirmar** sempre antes de desativar contas

---

## 🎯 Casos de Uso

### Caso 1: Funcionário mudou de escola
```
Origem: maria.silva@escolaantiga.com.br
Destino: maria.silva@escolanova.com.br
Ação: Copiar tudo + Desativar origem
```

### Caso 2: Troca de domínio institucional
```
Origem: joao@old.raizeducacao.com.br
Destino: joao@raizeducacao.com.br
Ação: Copiar tudo + Desativar origem
```

### Caso 3: Backup antes de desligamento
```
Origem: colaborador@empresa.com.br
Destino: backup.colaborador@empresa.com.br
Ação: Copiar tudo + Manter origem ativa (apenas backup)
```

---

## 🚀 Próximos Passos

Ver arquivo `SUGESTOES_MELHORIAS_GUI.md` para funcionalidades futuras planejadas.

**Principais melhorias previstas:**
1. Seleção seletiva de arquivos/pastas
2. Estimativa de tempo
3. Migração em lote (múltiplos usuários)
4. Agendamento de migração
5. Dashboard com estatísticas

---

## 📞 Suporte

**Desenvolvido por:** Claude Code + Diego Paixão
**E-mail:** diego.paixao@raizeducacao.com.br
**Última atualização:** 02/02/2026

---

## 📄 Licença

Uso interno - Raiz Educação

---

**Versão atual:** 1.0
**Próxima versão planejada:** 1.1 (com seleção de arquivos)

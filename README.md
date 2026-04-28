# 🚀 Migrador de Google Drive - Raiz Educação

**Versão:** 2.0
**Data:** 04/03/2026
**Status:** ✅ Produção

---

## 📋 Descrição

Sistema completo para migrar arquivos entre contas do Google Drive com interface gráfica intuitiva.

**Desenvolvido para:** Transferência de arquivos quando funcionários mudam de e-mail corporativo

**Funcionalidades:**
- ✅ Interface com identidade visual Raiz Educação (laranja + azul)
- ✅ Validação automática de e-mails com borda colorida
- ✅ Teste de conexão antes de migrar
- ✅ Cópia completa de arquivos
- ✅ Desativação automática da conta antiga
- ✅ Progresso visual em tempo real com stats (Total / Sucesso / Erro)
- ✅ Diálogos modernos via CTkMessagebox
- ✅ Relatórios automáticos

---

## 🚀 Quick Start

### Opção 1: Duplo Clique (Mais Fácil)

1. Duplo clique em **`EXECUTAR_GUI.bat`**
2. Escolha versão (1 ou 2)
3. Use a interface

### Opção 2: Manual

```bash
# Versão Standard (sem instalação)
python migrador_drive_gui.py

# Versão Premium v2.0 (paleta Raiz Educação)
pip install customtkinter CTkMessagebox
python migrador_drive_gui_moderno.py
```

---

## 📁 Estrutura do Projeto

```
Migrador Google Drive/
│
├── 🚀 EXECUTAR_GUI.bat          ← CLIQUE AQUI PARA EXECUTAR
│
├── Scripts Principais
│   ├── migrador_drive_gui.py          (Interface Standard)
│   ├── migrador_drive_gui_moderno.py  (Interface Premium)
│   ├── migrar_drive_valeria.py        (Script CLI)
│   └── testar_acesso_valeria.py       (Teste de conexão)
│
├── Credenciais
│   └── credenciais/
│       ├── painel_raiz.json
│       ├── painel_sapereira.json
│       ├── painel_apogeu.json
│       └── painel_integra.json
│
├── Documentação 📖
│   ├── README.md (este arquivo)
│   ├── README_GUI.md                   (Manual completo)
│   ├── README_MIGRACAO_DRIVE.md        (Guia CLI)
│   ├── SUGESTOES_MELHORIAS_GUI.md      (40 melhorias futuras)
│   ├── RESUMO_PROJETO_GUI.md           (Visão executiva)
│   ├── HISTORICO_SESSAO_02_FEV_2026.md (Histórico v1.0)
│   └── HISTORICO_SESSAO_04_MAR_2026.md (Histórico v2.0 — redesign)
│
├── Configuração
│   ├── requirements.txt
│   └── .env
│
└── Relatórios (gerados automaticamente)
    └── relatorio_migracao_*.json
```

---

## 📖 Documentação

### Leia Primeiro
👉 **`README_GUI.md`** - Manual completo do usuário

### Outros Documentos
- **`RESUMO_PROJETO_GUI.md`** - Visão geral executiva
- **`HISTORICO_SESSAO_02_FEV_2026.md`** - Onde paramos e próximos passos
- **`SUGESTOES_MELHORIAS_GUI.md`** - Melhorias futuras planejadas

---

## 🎯 Caso de Uso Exemplo

### Situação: Valéria Campos
- **De:** Colégio Unificado → Colégio Americano
- **E-mail antigo:** valeria.campos@unificado.com.br
- **E-mail novo:** valeria.campos@americanobilingue.com.br

### Solução
1. Abrir `EXECUTAR_GUI.bat`
2. Preencher e-mails
3. Marcar "Desativar conta origem"
4. Clicar "Migrar"
5. Aguardar conclusão

**Resultado:**
- ✅ Todos arquivos copiados
- ✅ Acesso apenas à nova conta
- ✅ Relatório automático gerado

---

## 🔧 Instalação e Requisitos

### Pré-requisitos
- ✅ Python 3.13+
- ✅ Credenciais Google configuradas
- ✅ Conexão com internet

### Instalar Dependências

```bash
# Bibliotecas essenciais
pip install -r requirements.txt

# Opcional: Interface premium
pip install customtkinter
```

---

## ⚙️ Configuração

### Painéis Suportados

| Painel | Admin | Domínios |
|--------|-------|----------|
| Raiz Educação | diego.paixao@raizeducacao.com.br | raizeducacao.com.br, unificado.com.br, americanobilingue.com.br, ... |
| Sá Pereira | diego.paixao@escolasap.com.br | sapereira.com.br, escolasap.com.br, ... |
| Apogeu | diego.paixao@colegioapogeu.com.br | colegioapogeu.com.br, ... |
| Integra | diego.paixao@escolaintegra.com | escolaintegra.com, ... |

---

## 🆘 Troubleshooting

### Erro: "Credenciais inválidas"
Verificar se `credenciais/painel_*.json` existe

### Erro: "E-mail não encontrado"
Verificar se e-mail está no painel selecionado

### Interface não abre
```bash
# Verificar Python
python --version

# Testar importação
python -c "import tkinter"
```

---

## 📊 Versões

### Standard vs Premium

| Feature | Standard | Premium |
|---------|----------|---------|
| Instalação | ✅ Nenhuma | CustomTkinter |
| Visual | Nativo | Moderno |
| Tema Escuro | ❌ | ✅ |
| Funcionalidades | Completo | Completo |

**Recomendação:**
- **Standard:** Uso geral, sem instalação
- **Premium:** Apresentações, melhor visual

---

## 🎯 Próximos Passos

### Imediato
1. Executar migração da Valéria
2. Verificar sucesso
3. Reativar Totvs (manual)

### Futuro
- Seleção seletiva de arquivos
- Estimativa de tempo
- Migração em lote
- Dashboard de métricas

Ver `SUGESTOES_MELHORIAS_GUI.md` para detalhes.

---

## 📞 Suporte

**Desenvolvedor:** Diego Paixão
**E-mail:** diego.paixao@raizeducacao.com.br
**Organização:** Raiz Educação
**Departamento:** TI

---

## 📄 Licença

Uso interno - Raiz Educação

---

## 🎉 Status

```
✅ PROJETO COMPLETO
✅ INTERFACE GRÁFICA FUNCIONAL
✅ DOCUMENTAÇÃO COMPLETA
✅ PRONTO PARA PRODUÇÃO

🚀 COMECE AGORA: Duplo clique em EXECUTAR_GUI.bat
```

---

**Última atualização:** 04/03/2026
**Versão:** 2.0 — Interface Raiz Educação
**Próxima versão:** 2.1 (tooltips + CTkTable)

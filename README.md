# 📈 `TN_dashdiario_bot` — Dashboard Inteligente, Podcast MP3 & Consolidador Estratégico

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white)](https://www.python.org/)
[![Zero-API Ready](https://img.shields.io/badge/Modo%20Padr%C3%A3o-100%25%20Zero--API-10b981)](#)
[![GitHub Actions](https://img.shields.io/badge/Execu%C3%A7%C3%A3o-GitHub%20Actions%20%7C%20Local-2563eb?logo=githubactions&logoColor=white)](#)
[![Delivery](https://img.shields.io/badge/Entrega-Telegram%20%2B%20E--mail%20SMTP-7c3aed)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b.svg)](./LICENSE)

Um motor open-source, sanitizado e pronto para qualquer nicho que **coleta, deduplica, traduz, classifica e consolida notícias e tendências** — entregando automaticamente no **Canal do Telegram** e/ou por **E-mail**:
1. 📄 **Dashboard HTML 100% offline** (com gráficos SVG de **Top Temas** e **Principais Hashtags**, painel de **Insights Estratégicos**, busca, filtros e tema claro/escuro);
2. 🎙️ **Podcast de bancada em MP3** (2 vozes neurais PT-BR gratuitas via `edge-tts`);
3. 📦 **Base estruturada (JSONL + CSV)** pronta para **consolidação mensal ou anual**, geração de **leads**, planejamento de **campanhas de marketing** (redes sociais ou institucionais) e **reposicionamento estratégico**.

---

## ⚡ Como funciona (Arquitetura em Movimento)

![Arquitetura animada do TN_dashdiario_bot](./docs/assets/arquitetura-motion.svg)

---

## 🎯 Principais Funcionalidades

- **Adaptável a qualquer área:** marketing, negócios, saúde, educação, tecnologia, agronegócio, comunicação institucional, etc.
- **Mini-Questionário de Configuração (IA ou Terminal):**
  - Use [`docs/PROMPT_IA_SETUP.md`](./docs/PROMPT_IA_SETUP.md) para que sua IA faça as perguntas, **prospecte fontes abertas automaticamente** (ou use as que você indicar) e gere seu `config/radar.yaml`;
  - Ou rode `python -m src.setup_wizard` direto no terminal.
- **Periodicidade e Horário Flexíveis:** geração **diária, semanal, quinzenal ou mensal**, no horário exato escolhido — rodando **localmente na sua máquina** ou **100% gratuito na nuvem via GitHub Actions**.
- **Entrega Dupla (Telegram + E-mail):** posta o resumo executivo, o podcast MP3 e o HTML offline no **Canal do Telegram** e/ou envia por **E-mail (SMTP)** para um ou vários destinatários.
- **Consolidador Estruturado Mensal e Anual (`src/consolidator.py`):** agrupa todos os itens coletados ao longo do mês ou do ano em relatórios HTML + CSV para análise longitudinal, geração de leads e reposicionamento de campanhas.
- **Modo Avançado Opcional (Meta API & YouTube API):** suporte nativo e opcional à **YouTube Data API v3** e **Meta Graph API** para métricas mais profundas (views, likes, comentários, hashtags), com guia dedicado e boas práticas de segurança.

---

## 🖼️ Demonstração Real (Dados Fictícios — *Algoritmo e Retenção em Redes Sociais*)

Abaixo está um exemplo real gerado pelo motor do repositório usando dados **100% fictícios** no nicho **Algoritmo e Retenção em Redes Sociais**:

👉 **Abrir/baixar o HTML offline de demonstração:** [`docs/demo/demo-algoritmo-retencao.html`](./docs/demo/demo-algoritmo-retencao.html)

![Preview do Dashboard HTML Offline — Algoritmo e Retenção em Redes Sociais](./docs/demo/preview-dashboard.png)

### 🎙️ Prévia do Podcast em MP3 (2 Vozes Neurais PT-BR)

O sistema transforma os principais destaques em um **podcast de bancada** natural entre duas vozes neurais em português (**Antônio** e **Francisca**), sem custo de API paga.

- 🔊 **Ouça/baixe o trecho inicial real (MP3, ~25s):** [`docs/demo/podcast-preview.mp3`](./docs/demo/podcast-preview.mp3)
- 📝 **O que você ouve nessa prévia:**
  > **Antônio:** *"Olá! Bem-vindos ao Radar Algoritmo e Retenção em Redes Sociais, edição demonstrativa do TN Dash Diário Bot. Eu sou o Antônio."*
  > **Francisca:** *"E eu sou a Francisca! Hoje consolidamos os sinais mais quentes sobre retenção nos primeiros três segundos, alcance orgânico em Reels, YouTube Shorts e SEO social."*
  > **Antônio:** *"Para abrir a bancada, um estudo aponta que vídeos curtos com retenção inicial acima de 72% e alto volume de envios por mensagem direta multiplicam o alcance fora da base. Confira os gráficos, hashtags e insights no painel HTML offline!"*

---

## 📚 Documentação Passo a Passo

| Guia | O que você encontra lá |
| :--- | :--- |
| 📘 **[Guia Completo Passo a Passo](./docs/GUIA_COMPLETO_PASSO_A_PASSO.md)** | Links para download dos apps, contas necessárias, **o que é `CHAT_ID`**, criar bot no `@BotFather`, obter `TELEGRAM_BOT_TOKEN`, criar canal, adicionar bot como **ADM**, obter `CHAT_ID` pelo **`@RawDataBot`**, configurar **E-mail SMTP**, agendar **Local** ou **GitHub Actions** (diário/semanal/quinzenal/mensal). |
| 🤖 **[Mini-Questionário p/ IA](./docs/PROMPT_IA_SETUP.md)** | Prompt pronto para colar no Antigravity, ChatGPT, Claude ou Gemini e gerar toda a configuração do seu nicho automaticamente. |
| ⚡ **[Guia de APIs Avançadas (Meta & YouTube)](./docs/GUIA_APIS_AVANCADAS.md)** | Passo a passo para gerar tokens/chaves da **YouTube Data API v3** e **Meta Graph API**, métricas avançadas coletadas e **alertas sobre uso de contas secundárias** por risco de bloqueio/banimento. |

---

## 📊 Como usar os dados consolidados na prática (Leads, Marketing e Reposicionamento)

A cada execução, o `TN_dashdiario_bot` salva automaticamente um histórico limpo e estruturado em `data/archive/YYYY-MM.jsonl` e `data/archive/YYYY-MM.csv`.

No fechamento do mês ou do ano, basta rodar:

```bash
# Consolidado Mensal (gera HTML executivo + CSV unificado em output/)
python -m src.consolidator --period 2026-12

# Consolidado Anual
python -m src.consolidator --period 2026
```

**Aplicações práticas para negócios, criadores e equipes de comunicação:**
- **🧲 Geração de Leads:** identifique quais dores e hashtags mais se repetiram no trimestre para criar iscas digitais, checklists, webinars e anúncios com alta taxa de conversão.
- **📣 Campanhas em Redes Sociais e Institucionais:** priorize os temas de maior tração comprovada e use os termos do gráfico de hashtags em títulos, legendas, roteiros de Reels/Shorts e SEO social.
- **🧭 Reposicionamento de Campanhas:** abra o CSV consolidado no Excel, Google Sheets, Looker Studio ou Power BI (ou suba em uma IA) para comparar a evolução mês a mês e reposicionar criativos e discursos antes que o mercado sature.

---

## 🚀 Início Rápido (Teste Local em 2 minutos)

```bash
git clone https://github.com/thalesnola/TN_dashdiario_bot.git
cd TN_dashdiario_bot
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

# 1) (Opcional) Personalize com o mini-questionário interativo:
python -m src.setup_wizard

# 2) Rode um teste 100% seguro sem enviar nada (gera HTML e MP3 em output/):
# PowerShell:
$env:DRY_RUN="true"; python -m src.main
# Linux / Mac:
# DRY_RUN=true python -m src.main
```

---

## 🔐 Checklist de Segurança

- ✅ **Nunca** faça commit do arquivo `.env` (ele já está listado no `.gitignore`).
- ✅ No **GitHub Actions**, armazene tokens e senhas apenas em **Settings → Secrets and variables → Actions**.
- ✅ Ao usar **Meta API** ou **YouTube API**, utilize preferencialmente **contas secundárias/dedicadas** e respeite os limites oficiais de requisição.
- ✅ Se for versionar seus próprios arquivos de histórico (`data/archive/`) no GitHub, mantenha seu fork como **repositório privado**.

---

## 📁 Estrutura do Repositório

```text
TN_dashdiario_bot/
├── .github/workflows/
│   ├── radar_schedule.yml          # Execução agendada (diária/semanal/quinzenal/mensal)
│   └── consolidacao_periodica.yml  # Consolidador mensal/anual sob demanda
├── assets/
│   └── kikico-logo.jpg             # Logomarca embutida em base64 no rodapé do HTML
├── config/
│   └── radar.yaml                  # Configuração de exemplo (Algoritmo & Retenção)
├── docs/
│   ├── assets/arquitetura-motion.svg
│   ├── demo/
│   │   ├── demo-algoritmo-retencao.html
│   │   ├── preview-dashboard.png
│   │   └── podcast-preview.mp3
│   ├── GUIA_COMPLETO_PASSO_A_PASSO.md
│   ├── PROMPT_IA_SETUP.md
│   └── GUIA_APIS_AVANCADAS.md
├── scripts/
│   ├── agendar_windows.ps1         # Agendamento local no Windows Task Scheduler
│   ├── rodar_local.cmd             # Atalho de execução local no Windows
│   └── gerar_demo.py               # Gerador dos arquivos fictícios de demonstração
├── src/
│   ├── collector.py                # Coleta RSS/Atom/Google News + opcional YT/Meta API
│   ├── processor.py                # Deduplicação, tradução PT-BR, hashtags e insights
│   ├── html_gen.py                 # Gerador do Dashboard HTML 100% offline + bloco KIKICO
│   ├── podcast_gen.py              # Gerador do Podcast MP3 (2 vozes neurais PT-BR)
│   ├── telegram_sender.py          # Envio para Canal do Telegram
│   ├── email_sender.py             # Envio por E-mail SMTP (HTML + anexos)
│   ├── consolidator.py             # Consolidador mensal/anual (HTML + CSV)
│   ├── setup_wizard.py             # Mini-questionário interativo no terminal
│   ├── storage.py                  # Controle de vistos + arquivo estruturado JSONL/CSV
│   └── main.py                     # Orquestrador principal
├── .env.example
├── .gitignore
├── LICENSE
└── requirements.txt
```

---

## 🌟 Projeto Apoiado

Todo Dashboard HTML gerado por este projeto carrega no rodapé o bloco de divulgação do **Mini-mundo de KIKICO**:
- 🌐 Site: [kikico.com.br](https://kikico.com.br/)
- ▶️ YouTube: [@minimundodokikico](https://www.youtube.com/@minimundodokikico)
- 📸 Instagram: [@minimundodokikico](https://www.instagram.com/minimundodokikico)

> *"Feito por família, para famílias! Conheça e compartilhe!"*

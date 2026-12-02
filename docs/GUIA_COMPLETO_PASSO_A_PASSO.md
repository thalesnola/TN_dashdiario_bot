# 📘 Guia Completo Passo a Passo — `TN_dashdiario_bot`

Este guia foi escrito para que qualquer pessoa — mesmo sem experiência prévia em automação — consiga colocar o **`TN_dashdiario_bot`** no ar do zero, rodando **localmente no computador** ou **100% gratuito na nuvem via GitHub Actions**, com entrega no **Telegram** e/ou por **E-mail**.

---

## 1. Programas para baixar e Contas que você precisa criar

### 📥 Aplicativos / Ferramentas (links oficiais de download)

| Ferramenta | Para que serve | Obrigatório? | Link oficial |
| :--- | :--- | :---: | :--- |
| **Telegram** (Desktop / Mobile) | Criar o bot, o canal e receber o dashboard + podcast | Recomendado | [telegram.org/apps](https://telegram.org/apps) |
| **Python 3.11+** | Rodar o robô localmente no seu computador | Apenas p/ modo local | [python.org/downloads](https://www.python.org/downloads/) |
| **Git** | Baixar (clonar) e atualizar o repositório | Apenas p/ modo local | [git-scm.com/downloads](https://git-scm.com/downloads) |
| **FFmpeg** | Mixagem suave das faixas do podcast MP3 | Opcional (modo local) | [gyan.dev/ffmpeg/builds](https://www.gyan.dev/ffmpeg/builds/) ou `winget install Gyan.FFmpeg` |
| **VS Code** | Editor amigável para editar o `config/radar.yaml` e `.env` | Opcional | [code.visualstudio.com](https://code.visualstudio.com/download) |

> **Dica:** Se você for rodar **100% pelo GitHub Actions**, não precisa instalar Python, Git nem FFmpeg no seu computador — tudo roda nos servidores gratuitos do GitHub!

### 👤 Contas necessárias

1. **Conta no GitHub (gratuita):** [github.com/signup](https://github.com/signup) — para fazer o Fork (ou usar como template) do repositório e rodar o agendamento na nuvem.
2. **Conta no Telegram (gratuita):** para criar o bot no `@BotFather` e o canal de destino.
3. **Conta de E-mail com SMTP (opcional):** caso queira receber também (ou somente) por e-mail — funciona com **Gmail**, **Outlook/Office 365** ou e-mail corporativo.
4. **Contas opcionais para Prospecção Avançada (somente se quiser APIs):** Google Cloud Console (YouTube API) e Meta for Developers (Instagram/Facebook API). *Use preferencialmente contas secundárias — veja o [Guia de APIs Avançadas](./GUIA_APIS_AVANCADAS.md).*

---

## 2. Configurando o Telegram (BotFather, Canal e `CHAT_ID`)

### O que é o `CHAT_ID`?
O **`CHAT_ID`** é o identificador numérico único que o Telegram usa para saber **exatamente em qual canal, grupo ou conversa** o seu bot deve postar.
- Para conversas privadas, ele é um número positivo (ex: `123456789`).
- Para **canais e supergrupos**, ele sempre começa com **`-100`** (ex: `-1001987654321`).

---

### Passo 2.1 — Criar o Bot no `@BotFather` e obter o `TELEGRAM_BOT_TOKEN`
1. Abra o Telegram e pesquise por **`@BotFather`** (verifique o selo azul oficial).
2. Clique em **Iniciar** (`/start`) e envie o comando:
   ```text
   /newbot
   ```
3. Escolha um **Nome de exibição** para o seu bot (ex: `Radar Algoritmo Diário`).
4. Escolha um **Username** terminando obrigatoriamente em `bot` (ex: `meu_radar_algoritmo_bot`).
5. O `@BotFather` responderá com uma mensagem contendo o seu **Token HTTP API**, parecido com:
   ```text
   123456789:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
6. **Guarde esse valor com segurança:** ele é o seu **`TELEGRAM_BOT_TOKEN`**. *Nunca publique seu token em código ou prints!*

---

### Passo 2.2 — Criar o Canal e inserir o Bot como Administrador
1. No Telegram, clique em **Novo Canal** (*New Channel*).
2. Dê um nome e uma descrição ao canal (pode ser **Privado** ou **Público**).
3. Abra as configurações do canal → **Administradores** → **Adicionar Administrador**.
4. Pesquise pelo `@username` do bot que você acabou de criar no BotFather.
5. Confirme dando permissão de **Postar Mensagens** (*Post Messages*) e salve.

---

### Passo 2.3 — Descobrir o `CHAT_ID` pelo Telegram Bot Raw (`@RawDataBot`)
1. No canal que você acabou de criar, envie uma mensagem qualquer (ex: `teste`).
2. Pesquise no Telegram pelo bot **`@RawDataBot`** (Telegram Bot Raw) e clique em **Iniciar** (`/start`).
3. Volte ao seu canal, clique com o botão direito (ou segure no celular) na mensagem `teste` e escolha **Encaminhar** (*Forward*) para o **`@RawDataBot`**.
4. O `@RawDataBot` responderá com um bloco JSON. Procure o trecho **`forward_from_chat`** (ou `forward_origin.chat`):
   ```json
   "forward_from_chat": {
     "id": -1001234567890,
     "title": "Meu Canal de Radar",
     "type": "channel"
   }
   ```
5. Copie o número completo do campo `"id"` **incluindo o sinal de menos** (ex: `-1001234567890`). Esse é o seu **`TELEGRAM_CHAT_ID`**!

---

## 3. Configurando o Envio por E-mail (além do Telegram)

O `TN_dashdiario_bot` permite enviar o resumo executivo **também por e-mail** (ou somente por e-mail, se você preferir não usar Telegram). O e-mail enviado inclui:
- Corpo formatado em HTML com os principais destaques, tema líder e hashtags em alta;
- **Dashboard HTML 100% offline em anexo** (para abrir no navegador ou celular sem internet);
- **Podcast MP3 em anexo (opcional)**, ativado com `EMAIL_ATTACH_AUDIO=true`;
- Suporte a **múltiplos destinatários** separados por vírgula (`EMAIL_TO=pessoa1@empresa.com,pessoa2@empresa.com`).

### Passo a passo para Gmail (usando Senha de App — seguro e gratuito)
1. Acesse sua Conta Google → **Segurança** → ative a **Verificação em duas etapas**.
2. Acesse **[myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)**.
3. Em "Nome do app", digite `TN Dash Diario Bot` e clique em **Criar**.
4. O Google exibirá uma senha de **16 letras** (ex: `abcd efgh ijkl mnop`). Remova os espaços ao colar em `SMTP_PASSWORD`.
5. Configure as variáveis (no `.env` local ou nos Secrets do GitHub):
   ```env
   EMAIL_ENABLED=true
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USER=seu.email@gmail.com
   SMTP_PASSWORD=abcdefghijklmnop
   EMAIL_FROM=seu.email@gmail.com
   EMAIL_TO=equipe@suaempresa.com,voce@gmail.com
   EMAIL_ATTACH_AUDIO=false
   ```

> **Usando Outlook / Office 365?** Troque apenas `SMTP_HOST=smtp.office365.com` e `SMTP_PORT=587`.

---

## 4. Personalizando seu Radar (Mini-Questionário com IA ou Assistente)

Você tem duas formas super rápidas de configurar o `config/radar.yaml` para a **sua área**:

- **Opção A — Com sua IA favorita (recomendado):** abra [`docs/PROMPT_IA_SETUP.md`](./PROMPT_IA_SETUP.md), copie o prompt e cole no Antigravity, ChatGPT, Claude ou Gemini. A IA fará um mini-questionário (área, fontes próprias ou prospecção automática, frequência e horário) e entregará o `config/radar.yaml` e o agendamento prontos!
- **Opção B — Assistente no terminal Python:**
  ```bash
  python -m src.setup_wizard
  ```

---

## 5. Como rodar e agendar (Nuvem no GitHub Actions OU Máquina Local)

### ☁️ Opção 1 — Rodar 100% na nuvem com GitHub Actions (recomendado)

1. Clique em **Fork** no topo deste repositório para criar uma cópia na sua conta do GitHub *(dica: se for salvar históricos ou dados internos, mude a visibilidade do seu repositório para **Private** em Settings → General → Danger Zone)*.
2. Edite o arquivo `config/radar.yaml` com o seu nicho e fontes.
3. Edite o horário em `.github/workflows/radar_schedule.yml` usando a tabela abaixo (**Horário de Brasília = UTC - 3**, logo **UTC = Brasília + 3h**):

| Periodicidade | Horário desejado (Brasília) | Expressão `cron` (UTC) |
| :--- | :---: | :--- |
| **Diária** | 07:00 BRT | `0 10 * * *` |
| **Diária** | 18:30 BRT | `30 21 * * *` |
| **Semanal** (segunda-feira) | 08:00 BRT | `0 11 * * 1` |
| **Quinzenal** (dias 1 e 15) | 07:30 BRT | `30 10 1,15 * *` |
| **Mensal** (dia 1º do mês) | 09:00 BRT | `0 12 1 * *` |

4. Vá em **Settings → Secrets and variables → Actions → New repository secret** e cadastre:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`
   - *(Opcional para E-mail)* `EMAIL_ENABLED` (`true`), `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `EMAIL_FROM`, `EMAIL_TO`
   - *(Opcional para APIs Avançadas)* `YOUTUBE_API_KEY`, `META_ACCESS_TOKEN`, `META_IG_USER_ID`
5. Vá na aba **Actions**, clique em **TN Dash Diário — Execução Automática** e aperte **Run workflow** para testar na hora!

---

### 💻 Opção 2 — Rodar localmente na sua máquina

1. Clone o repositório e entre na pasta:
   ```bash
   git clone https://github.com/thalesnola/TN_dashdiario_bot.git
   cd TN_dashdiario_bot
   ```
2. Crie o ambiente virtual e instale as dependências:
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .\.venv\Scripts\Activate.ps1
   # Linux / Mac:
   # source .venv/bin/activate

   pip install -r requirements.txt
   ```
3. Copie `.env.example` para `.env` e preencha seus dados:
   ```bash
   copy .env.example .env
   ```
4. Faça um teste seguro sem enviar mensagens (`DRY_RUN=true`):
   ```powershell
   $env:DRY_RUN="true"; python -m src.main
   ```
   Abra o arquivo `.html` gerado em `output/` para conferir o resultado!
5. Para agendar automaticamente no **Windows (Agendador de Tarefas)**:
   ```powershell
   .\scripts\agendar_windows.ps1 -Hora "07:00" -Periodicidade "diario"
   # Outras opções de Periodicidade: diario | semanal | quinzenal | mensal
   ```
   No **Linux/Mac (`crontab -e`)**:
   ```cron
   0 7 * * * cd /caminho/para/TN_dashdiario_bot && .venv/bin/python -m src.main >> output/cron.log 2>&1
   ```

---

## 6. Consolidando Dados Estruturados (Mensal e Anual)

A cada execução, o sistema grava os dados estruturados em `data/archive/YYYY-MM.jsonl` e `data/archive/YYYY-MM.csv`.
Para gerar um **Relatório Estratégico Consolidado (HTML + CSV)**:

```bash
# Consolidado de um mês específico:
python -m src.consolidator --period 2026-12

# Consolidado do ano inteiro:
python -m src.consolidator --period 2026
```

Os arquivos `output/consolidado-2026-12.html` e `output/consolidado-2026-12.csv` ficam prontos para apoiar:
- **Geração de leads** (identificar dores e hashtags mais quentes para criar iscas digitais e anúncios);
- **Campanhas de marketing em redes sociais ou institucionais** (priorizar pautas de maior tração);
- **Reposicionamento de campanhas** (comparar meses/trimestres e ajustar discurso antes da saturação).

---

## 7. Próximo nível: Prospecção Avançada via Meta API e YouTube API

Quer ir além de RSS e Google News e coletar métricas profundas (visualizações, curtidas, comentários e posts de destaque por hashtag)?
👉 Leia o passo a passo completo e os alertas de segurança em **[`docs/GUIA_APIS_AVANCADAS.md`](./GUIA_APIS_AVANCADAS.md)**.

# 🤖 Mini-Questionário de Onboarding com IA (`PROMPT_IA_SETUP`)

Copie o prompt abaixo e cole na sua IA favorita (**Antigravity, ChatGPT, Claude ou Gemini**).
A IA fará perguntas rápidas sobre a sua área, prospectará automaticamente as melhores fontes abertas (ou usará as que você informar) e entregará o seu `config/radar.yaml` e o agendamento prontinhos para usar!

---

## 📋 Prompt pronto para copiar e colar

```text
Você é um especialista em arquitetura de inteligência de mercado e configuração do projeto open-source TN_dashdiario_bot.

Sua missão é conduzir um MINI-QUESTIONÁRIO interativo comigo (uma etapa por vez, de forma objetiva e clara) para criar a configuração personalizada do meu dashboard automatizado.

Faça as seguintes perguntas:
1. Qual é a ÁREA / NICHO e o OBJETIVO principal do meu dashboard? (ex: vendas B2B, saúde, educação, algoritmo e retenção em redes sociais, comunicação institucional, agronegócio, tecnologia, etc.)
2. Sobre as FONTES de informação:
   - Opção A: Eu já tenho sites, blogs, canais ou portais específicos que quero monitorar (vou listar os links/nomes);
   - Opção B: Prefiro que VOCÊ (IA) prospecte automaticamente as melhores fontes abertas (Google News RSS, feeds RSS/Atom de referência no Brasil e no mundo) para esse nicho;
   - Opção C: Híbrido (minhas fontes + sugestões da IA).
3. Qual a PERIODICIDADE e o HORÁRIO EXATO (horário de Brasília) que eu quero receber o dashboard?
   - Diário, Semanal, Quinzenal ou Mensal + horário (ex: 07:00 BRT).
4. Onde pretendo rodar a automação?
   - GitHub Actions (100% na nuvem, gratuito) OU Máquina Local (Windows/Linux/Mac).
5. Quais canais de entrega quero usar?
   - Canal do Telegram, E-mail (SMTP), ou ambos?
6. Quero começar no modo 100% Zero-API (gratuito e sem chaves) ou também quero ativar a prospecção avançada via YouTube Data API v3 e/ou Meta Graph API?

Após eu responder, gere para mim:
1) O arquivo completo `config/radar.yaml` seguindo exatamente a estrutura do TN_dashdiario_bot (com `profile`, `settings` com `lookback_hours` compatível com a periodicidade, `keywords`, `topic_taxonomy` com 4 a 5 temas estratégicos, `sources` com URLs reais de RSS/Google News RSS e bloco `advanced_sources`);
2) A linha `cron` exata convertida de Horário de Brasília (BRT, UTC-3) para UTC para o arquivo `.github/workflows/radar_schedule.yml` (ou o comando do `scripts/agendar_windows.ps1` se for local);
3) Três sugestões de como usar a consolidação mensal/anual dos dados desse nicho para gerar leads, insights e campanhas de marketing.

Comece agora me fazendo as perguntas de forma organizada!
```

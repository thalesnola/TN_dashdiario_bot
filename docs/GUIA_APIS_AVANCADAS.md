# ⚡ Guia de Prospecção Avançada — Meta Graph API & YouTube Data API v3

Por padrão, o `TN_dashdiario_bot` funciona **100% Zero-API** (RSS, Atom e Google News RSS), sem precisar de nenhuma chave paga ou cadastro em plataformas de desenvolvedor.

Porém, se você precisar de **dados mais profundos e detalhados** — como volume de visualizações, curtidas, comentários, desempenho real de vídeos recentes no YouTube ou posts de destaque por hashtag no Instagram — você pode ativar o **Modo Avançado** via **YouTube Data API v3** e **Meta Graph API**.

---

> [!CAUTION]
> **AVISO IMPORTANTE DE SEGURANÇA E RISCO DE BANIMENTO:**
> - **Prefira SEMPRE utilizar contas secundárias/dedicadas** (nunca sua conta pessoal principal nem a conta oficial principal do seu negócio) ao criar aplicativos de desenvolvedor, gerar tokens ou realizar coletas automatizadas.
> - Respeite rigorosamente os **limites de requisição (rate limits)** e os **Termos de Uso** da Meta e do Google. Coletas agressivas, frequência excessiva ou uso indevido de tokens podem resultar em **bloqueio temporário, suspensão do app ou banimento da conta**.
> - **Nunca** compartilhe nem faça commit das suas chaves/tokens no GitHub. Use sempre `.env` (local) ou **GitHub Actions Secrets** (nuvem).

---

## 1. O que a Prospecção Avançada desbloqueia?

| Recurso | Modo Padrão (Zero-API) | Modo Avançado (YouTube + Meta API) |
| :--- | :--- | :--- |
| **Fontes** | Google News, portais, blogs, podcasts RSS | Tudo do Zero-API **+** YouTube Data API v3 **+** Meta Graph API |
| **Métricas detalhadas** | Título, resumo, fonte, data, temas e hashtags | Tudo anterior **+** `views`, `likes`, `comments` e tipo de mídia (`REELS`, `VIDEO`, `CAROUSEL`) |
| **Profundidade p/ Marketing** | Excelente para pautas e tendências | Ideal para benchmarks de retenção, engajamento real e auditoria de campanhas |
| **Custo / Setup** | Zero cadastro, zero token | Requer criação de apps no Google Cloud e Meta for Developers |

---

## 2. Passo a passo — YouTube Data API v3 (`YOUTUBE_API_KEY`)

1. Acesse o **[Google Cloud Console](https://console.cloud.google.com/)** usando uma **conta Google dedicada/secundária**.
2. Crie um novo projeto (ex: `tn-dashdiario-radar`).
3. No menu lateral, vá em **APIs e Serviços → Biblioteca** (*Library*).
4. Pesquise por **`YouTube Data API v3`** e clique em **Ativar** (*Enable*).
5. Vá em **APIs e Serviços → Credenciais** → **+ Criar Credenciais** → **Chave de API** (*API Key*).
6. Copie a chave gerada e clique em **Restringir chave**:
   - Em *Restrições de API*, marque **Restringir chave** e selecione apenas **`YouTube Data API v3`**.
7. Coloque a chave no seu `.env` (ou nos Secrets do GitHub):
   ```env
   YOUTUBE_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXX
   ```
8. No arquivo `config/radar.yaml`, ative o bloco:
   ```yaml
   advanced_sources:
     youtube_api:
       enabled: true
       queries:
         - "algoritmo instagram reels retencao"
         - "youtube shorts retention strategy"
       max_results_per_query: 5
       region_code: "BR"
   ```

> **Cota gratuita:** O Google oferece **10.000 unidades/dia** gratuitamente. Com 2 consultas diárias (`max_results_per_query: 5`), o consumo fica abaixo de **3% da cota diária**.

---

## 3. Passo a passo — Meta Graph API / Instagram (`META_ACCESS_TOKEN` e `META_IG_USER_ID`)

### Pré-requisitos (use conta dedicada/secundária!)
- Uma **conta Instagram Profissional** (Comercial ou Criador de Conteúdo) secundária;
- Uma **Página do Facebook** vinculada a essa conta do Instagram;
- Cadastro no **[Meta for Developers](https://developers.facebook.com/)**.

### Etapas de configuração
1. Acesse **[developers.facebook.com/apps](https://developers.facebook.com/apps/)** e clique em **Criar aplicativo** (*Create App*).
2. Escolha o caso de uso **Outro** → tipo **Empresa** (*Business*).
3. Dê um nome ao app (ex: `RadarAnalyticsLab`) e finalize a criação.
4. No painel do app, adicione o produto **Instagram Graph API** (ou **Login do Facebook para Empresas**).
5. Abra a ferramenta **[Graph API Explorer](https://developers.facebook.com/tools/explorer/)**:
   - Selecione o seu aplicativo;
   - Em *Permissões*, adicione: `instagram_basic`, `pages_show_list`, `instagram_manage_insights` (e `instagram_public_content_access` caso solicite revisão de app para hashtags públicas);
   - Clique em **Generate Access Token** e autorize a página/conta dedicada.
6. Para descobrir seu **`META_IG_USER_ID`**, faça uma chamada no Graph API Explorer para:
   ```text
   me/accounts?fields=name,instagram_business_account
   ```
   O campo `instagram_business_account.id` é o seu **`META_IG_USER_ID`**.
7. *(Recomendado)* Converta o token de curta duração em **Token de Longa Duração (60 dias)** usando o *Access Token Debugger* no portal Meta Developers.
8. Salve no `.env` ou nos Secrets do GitHub:
   ```env
   META_ACCESS_TOKEN=EAAGm0PX4ZCpsBA...
   META_IG_USER_ID=17841400000000000
   ```
9. Ative no `config/radar.yaml`:
   ```yaml
   advanced_sources:
     meta_api:
       enabled: true
       hashtags:
         - "marketingdigital"
         - "algoritmoinstagram"
       max_results_per_hashtag: 5
   ```

> **Atenção ao limite da Meta:** A API oficial de hashtags do Instagram limita a consulta a no máximo **30 hashtags únicas a cada 7 dias** por conta comercial. Mantenha de 2 a 5 hashtags estratégicas no `config/radar.yaml` para operar com folga e segurança.

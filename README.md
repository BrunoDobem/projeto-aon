# Meta Ads Analytics

Sistema completo de analytics para campanhas Meta Ads com FastAPI (Python) no backend e Next.js (React) no frontend.

## 🚀 Características

- **Dashboard Interativo**: Visualização de KPIs, gráficos e tabelas detalhadas
- **Comparação de Períodos**: Análise comparativa entre diferentes períodos
- **Breakdowns Granulares**: Segmentação por idade, gênero, região, dispositivo e posicionamento
- **Granularidade Variável**: Dados diários e horários
- **Ingestão Automática**: Sincronização com Meta Marketing API
- **Modo Mock**: Desenvolvimento sem credenciais da Meta
- **Multi-tenant**: Suporte a múltiplas contas e usuários
- **Alertas Inteligentes**: Sistema de targets e notificações

## 🏗️ Arquitetura

### Monorepo Structure
```
meta-ads-analytics/
├── apps/
│   ├── api/                 # FastAPI Backend
│   │   ├── app/            # Código da aplicação
│   │   ├── ingestion/      # Sistema de ingestão
│   │   ├── alembic/        # Migrações do banco
│   │   └── scripts/        # Scripts utilitários
│   └── web/                # Next.js Frontend
│       ├── src/
│       │   ├── app/        # App Router
│       │   ├── components/ # Componentes React
│       │   ├── hooks/      # Custom hooks
│       │   └── lib/        # Utilitários
├── packages/
│   └── shared/             # Tipos compartilhados
├── docker-compose.yml      # Orquestração de serviços
└── Makefile               # Comandos de desenvolvimento
```

### Stack Tecnológica

**Backend:**
- FastAPI + SQLAlchemy + Alembic
- PostgreSQL + Redis
- Pydantic para validação
- Meta Marketing API

**Frontend:**
- Next.js 14 + TypeScript
- Tailwind CSS + shadcn/ui
- TanStack Query + Table
- Recharts para gráficos

**Infraestrutura:**
- Docker + Docker Compose
- PostgreSQL para dados
- Redis para cache (opcional)

## 🚀 Quick Start

### Pré-requisitos

- Docker e Docker Compose
- Node.js 18+ (para desenvolvimento local)
- Python 3.11+ (para desenvolvimento local)

### 1. Clone o repositório

```bash
git clone <repository-url>
cd meta-ads-analytics
```

### 2. Configuração do ambiente

```bash
# Copiar arquivos de configuração
cp env.example .env
cp apps/api/env.example apps/api/.env
cp apps/web/env.example apps/web/.env

# Editar configurações conforme necessário
nano .env
```

### 3. Iniciar com Docker (Recomendado)

```bash
# Configurar ambiente completo
make setup

# Ou manualmente:
docker-compose up -d
```

### 4. Acessar aplicações

- **Frontend**: http://localhost:3000
- **API**: http://localhost:8000
- **Documentação**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/healthz

## 🛠️ Desenvolvimento

### Comandos Disponíveis

```bash
# Ver todos os comandos
make help

# Desenvolvimento local
make dev              # Iniciar ambiente de desenvolvimento
make install          # Instalar dependências
make migrate          # Executar migrações
make seed             # Popular com dados mock
make test             # Executar testes
make lint             # Verificar código
make format           # Formatar código

# Docker
make up               # Subir serviços
make down             # Parar serviços
make logs             # Ver logs
make clean            # Limpar tudo
```

### Desenvolvimento Local (Sem Docker)

#### Backend (API)

```bash
cd apps/api

# Instalar dependências
pip install -r requirements.txt

# Configurar banco (PostgreSQL rodando)
export DATABASE_URL="postgresql://postgres:password@localhost:5432/meta_ads_analytics"

# Executar migrações
alembic upgrade head

# Popular com dados mock
python scripts/seed_data.py

# Iniciar servidor
uvicorn main:app --reload
```

#### Frontend (Web)

```bash
cd apps/web

# Instalar dependências
npm install

# Iniciar servidor de desenvolvimento
npm run dev
```

## 📊 Funcionalidades

### Dashboard Principal

- **KPIs em Tempo Real**: Impressões, cliques, gastos, conversões, ROAS, etc.
- **Comparação de Períodos**: Análise de performance vs período anterior
- **Gráficos Interativos**: Séries temporais com Recharts
- **Filtros Avançados**: Por conta, campanha, período, granularidade

### Análise de Dados

- **Breakdowns Detalhados**: Idade, gênero, região, dispositivo, posicionamento
- **Granularidade Flexível**: Dados diários e horários
- **Tabelas Dinâmicas**: Ordenação, paginação, exportação CSV
- **Métricas Personalizadas**: CPA, ROAS, CTR, CPM, CPC

### Ingestão de Dados

- **Meta Marketing API**: Sincronização automática
- **Modo Mock**: Desenvolvimento sem credenciais
- **Backfill**: Importação de dados históricos
- **Agendamento**: Sincronização automática (a cada 3h)

### Sistema de Alertas

- **Targets Configuráveis**: CPA, ROAS, CTR, CPM, CPC
- **Avaliação Automática**: Comparação com metas definidas
- **Notificações**: Email, WhatsApp (futuro)

## 🔧 Configuração

### Variáveis de Ambiente

#### Raiz (.env)
```env
NODE_ENV=development
DATABASE_URL=postgresql://postgres:password@localhost:5432/meta_ads_analytics
REDIS_URL=redis://localhost:6379
META_APP_ID=
META_APP_SECRET=
META_WEBHOOK_VERIFY_TOKEN=
ENCRYPTION_KEY=your-32-byte-encryption-key-here
```

#### API (apps/api/.env)
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/meta_ads_analytics
REDIS_URL=redis://localhost:6379
META_APP_ID=
META_APP_SECRET=
META_WEBHOOK_VERIFY_TOKEN=
INGESTION_SCHEDULE_CRON=*/180 * * * *
ENCRYPTION_KEY=your-32-byte-encryption-key-here
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
```

#### Web (apps/web/.env)
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=Meta Ads Analytics
NEXT_PUBLIC_APP_VERSION=1.0.0
```

### Configuração da Meta API

1. Acesse [Facebook Developers](https://developers.facebook.com/)
2. Crie uma nova aplicação
3. Adicione o produto "Marketing API"
4. Configure as credenciais no arquivo `.env`
5. Execute o backfill para importar dados

## 📈 Modelo de Dados

### Principais Tabelas

- **ad_accounts**: Contas de anúncios
- **campaigns**: Campanhas
- **ad_sets**: Conjuntos de anúncios
- **ads**: Anúncios individuais
- **creatives**: Criativos
- **metrics_daily**: Métricas diárias
- **metrics_hourly**: Métricas horárias
- **targets**: Metas e alertas
- **tenants**: Organizações
- **users**: Usuários
- **api_credentials**: Credenciais de APIs

### Índices de Performance

- Índices compostos por data e IDs para consultas rápidas
- Índices por breakdowns para filtros eficientes
- Particionamento por data (futuro)

## 🧪 Testes

### Backend (API)

```bash
cd apps/api
pytest                    # Todos os testes
pytest tests/             # Testes específicos
pytest --cov=app         # Com cobertura
```

### Frontend (Web)

```bash
cd apps/web
npm test                  # Testes unitários
npm run test:e2e         # Testes E2E
npm run test:ui          # Interface de testes
```

## 🚀 Deploy

### Docker Compose (Produção)

```bash
# Construir imagens de produção
make prod-build

# Subir em produção
make prod-up
```

### VPS/Cloud

1. Configure servidor com Docker
2. Clone o repositório
3. Configure variáveis de ambiente
4. Execute `make prod-up`

### Hostinger VPS

```bash
# No servidor
git clone <repository-url>
cd meta-ads-analytics

# Configurar .env para produção
nano .env

# Subir serviços
make prod-up
```

## 📚 API Documentation

### Endpoints Principais

- `GET /healthz` - Health check
- `GET /api/v1/metrics/overview` - KPIs principais
- `GET /api/v1/metrics/timeseries` - Séries temporais
- `GET /api/v1/metrics/table` - Dados tabulares
- `POST /api/v1/ingestion/meta/backfill` - Importar dados
- `GET /api/v1/targets` - Gerenciar metas

### Documentação Interativa

Acesse http://localhost:8000/docs para documentação interativa da API.

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🆘 Suporte

- **Issues**: Use o sistema de issues do GitHub
- **Documentação**: Consulte a documentação da API em `/docs`
- **Logs**: Use `make logs` para debug

## 🔮 Roadmap

### Próximas Funcionalidades

- [ ] Conectores CRM (Shopify, WooCommerce)
- [ ] Sistema de atribuição avançado
- [ ] Alertas por email/WhatsApp
- [ ] Relatórios automatizados
- [ ] API de webhooks
- [ ] Dashboard mobile
- [ ] Machine Learning para otimização

### Melhorias Técnicas

- [ ] Cache Redis otimizado
- [ ] Particionamento de tabelas
- [ ] CDN para assets
- [ ] Monitoramento com Prometheus
- [ ] CI/CD pipeline
- [ ] Testes de carga

---

**Desenvolvido com ❤️ para otimizar campanhas Meta Ads**

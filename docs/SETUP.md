# Setup Detalhado - Total Links - Rastreamento Inteligente

## Pré-requisitos

### Sistema

- Linux / Mac / Windows (com WSL2 ou Docker Desktop)
- Git
- Docker & Docker Compose

### Versões

- Docker: 20.10+
- Docker Compose: 2.0+
- Node.js: 20+ (ou 18+)
- Python: 3.11+

## Instalação Local (Development)

### 1. Clonar Repositório
```bash
git clone <repo-url> TTLField
cd TTLField
```

### 2. Configurar Variáveis de Ambiente

```bash
# Copiar arquivo de exemplo
cp .env.example .env
```
Ajustes principais no `.env` para **desenvolvimento local**:

```env
ENVIRONMENT=development
APP_ENV=development
DEBUG=true
ENABLE_API_DOCS=true
VITE_API_URL=/api
```

> **Produção (AWS):** use `ENVIRONMENT=production`, `APP_ENV=production`, `DEBUG=false` e `ENABLE_API_DOCS=false` para manter `/docs`, `/redoc` e `/openapi.json` desabilitados (`404`).

### 3. Iniciar com Docker Compose

```bash
# Build e iniciar todos os serviços
docker compose up -d --build
# Verificar se todos estão rodando
docker compose ps
# Ver logs
docker compose logs -f backend
docker compose logs -f frontend
```

### 4. Aguardar Inicialização

```bash
# Esperar ~30s para o banco de dados estar pronto (healthy)
# Verificar saúde do backend
curl http://localhost:8000/health
```
### 5. Acessar Aplicação

- **Dashboard (via Nginx)**: http://localhost:5173
- **API Docs (apenas em `dev`/`development` com `ENABLE_API_DOCS=true`)**: http://localhost:8000/docs
- **Traccar**: http://localhost:8082
- **PostgreSQL**: localhost:5432 (database client necessário)

### 6. Autenticação e Usuários

O cadastro público aberto foi **desativado** por segurança. O acesso segue o modelo **invite-only** com RBAC (`admin` / `viewer`).

- Utilize o usuário administrador configurado no seed/ambiente inicial (`@totallinks.com.br`).
- Novos usuários são adicionados exclusivamente via fluxo de **convite** por um administrador.

## Desenvolvimento

### Backend

#### Setup Inicial

```bash
cd backend
# Criar virtual environment
python -m venv venv
# Ativar (Linux/Mac)
source venv/bin/activate
# Ativar (Windows PowerShell)
venv\Scripts\activate
# Instalar dependências
pip install -r requirements.txt
```

#### Executar em Development

```bash
# Com auto-reload
uvicorn app.main:app --reload --port 8000
# Acessar Swagger docs (requer ENVIRONMENT=development e ENABLE_API_DOCS=true)
# http://localhost:8000/docs
```
#### Criar Migrations (Alembic)
```bash
# Gerar migration automática
alembic revision --autogenerate -m "Descrição da mudança"
# Aplicar migrations
alembic upgrade head
# Reverter
alembic downgrade -1
```
#### Testes
```bash
# Executar testes
pytest
# Com cobertura
pytest --cov=app --cov-report=html
# Específico
pytest tests/test_auth.py -v
```
### Frontend

### Setup Inicial

```bash
cd frontend
# Instalar dependências
npm ci
```
#### Executar em Development

```bash
# Dev server com hot reload
npm run dev
# Acessar
# http://localhost:5173
```
#### Build para Produção
```bash
npm run build
# Preview do build
npm run preview
```
#### Nginx e Headers de Segurança
O container do frontend serve o build estático via **Nginx** na porta interna `8080`, usando:

- `frontend/nginx.conf`: proxy reverso para `/api/` e `/ws`, cache longo apenas em `/assets/` e revalidação curta para imagens da raiz (`public/`).

- `frontend/security-headers.conf`: snippet incluído nos blocos `location` para manter `CSP`, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy` e `Permissions-Policy`.
Para validar a sintaxe do Nginx:

```bash
docker compose run --rm frontend nginx -t
```

#### Linting e Formatting
```bash
# Lint
npm run lint
# Format (com Prettier)
npx prettier --write "src/**/*.{ts,tsx}"
```
## Troubleshooting

### Problema: Porta já em uso


```bash
# Linux/Mac
lsof -i :8000
lsof -i :5173
kill -9 <PID>
# Windows (PowerShell)
Get-NetTCPConnection -LocalPort 8000,5173 -ErrorAction SilentlyContinue
```

### Problema: Banco de dados não conecta

```bash
# Verificar se postgres está rodando
docker compose logs db
# Reiniciar
docker compose restart db
# Limpar volumes (apaga dados locais)
docker compose down -v
docker compose up -d
```
### Problema: Frontend não consegue conectar à API (CSP / CORS)
- Confirme se `VITE_API_URL=/api` está definido no `.env` e faça rebuild do frontend (`docker compose up -d --build frontend`).

- Verifique se o backend está saudável: `curl http://localhost:8000/health`.

- Caso precise chamar `http://localhost:8000` direto em desenvolvimento, adicione `http://localhost:8000 ws://localhost:8000` ao `connect-src` do `frontend/security-headers.conf`.

### Problema: `/docs` retorna `404 Not Found`
- Confirme no container se as variáveis foram carregadas:

  ```bash
  docker compose exec backend env | grep -E "APP_ENV|ENVIRONMENT|ENABLE_API_DOCS"
  ```

- Recrie o container após alterar o `.env`:

  ```bash
  docker compose up -d --force-recreate backend
  ```

- Em `production`, retornar `404` é o comportamento esperado.

### Problema: Dependências com problema



```bash
# Limpar cache npm
npm cache clean --force
rm -rf node_modules package-lock.json
npm install

# Ou Python
pip cache purge
pip install -r requirements.txt --force-reinstall
```
## Estrutura de Branches
```text
main                    # Produção (stable)
  ├── develop          # Desenvolvimento (staging)
  │   ├── feature/...  # Novas features
  │   ├── fix/...      # Correções
  │   └── chore/...    # Manutenção
```
## Commits Convencionais
```text

feat: nova feature
fix: correção de bug
docs: atualização de documentação
style: formatação de código / UI
refactor: refatoração de código
perf: melhoria de performance
test: adição de testes
chore: tarefas de manutenção / infra
```
## CI/CD Setup

### GitHub Actions
Criar arquivo `.github/workflows/main.yml`:
```yaml
name: CI/CD
on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ develop ]
jobs:
  test-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install -r backend/requirements.txt
      - run: pytest backend/tests
  test-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - run: cd frontend && npm ci
      - run: cd frontend && npm run lint
      - run: cd frontend && npm run build
  deploy:
    if: github.ref == 'refs/heads/main'
    needs: [test-backend, test-frontend]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Deploy to production
        run: echo "Deploying to production..."
```
## Monitoramento
### Logs
```bash
# Todos os serviços
docker compose logs -f
# Apenas backend com timestamps
docker compose logs --timestamps -f backend
```

### Health Checks
```bash
# Backend
curl -X GET http://localhost:8000/health
# Frontend
curl -I http://localhost:5173
# Database
docker compose exec db pg_isready -U tracker_user
```
## Backup & Restore
### Backup do Banco de Dados
```bash
docker compose exec db pg_dump -U tracker_user isp_tracker > backup.sql
gzip backup.sql
```
### Restore do Banco de Dados
```bash
gunzip backup.sql.gz
docker compose exec -T db psql -U tracker_user isp_tracker < backup.sql
```
## Suporte
- Email: suporte@totallinks.com.br
- Issues: GitHub
- Docs: `/docs`
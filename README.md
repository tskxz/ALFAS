# ALFAS

Plataforma web de literacia em saúde desenvolvida para estudantes do ensino básico e secundário, professores e profissionais de saúde.

## Funcionalidades

- **Formações:** Webinars e workshops temáticos com vídeos e materiais de apoio.
- **Avaliação de Aprendizagem:** O diagnóstico desbloqueia o conteúdo; o questionário final fica disponível depois de concluir os níveis. Respostas e progresso são guardados por utilizador.
- **Gamificação:** Atribuição de badges e certificados para pontuações a partir de 85% na avaliação final.
- **Biblioteca:** Artigos, notícias de saúde, agenda de eventos e destaques geridos pelo backoffice.
- **Consentimento Parental:** Validação de idade e recolha de autorização parental para menores.

## Atores do Sistema

- **Convidado:** Consulta conteúdos públicos e realiza o registo.
- **Utilizador Registado:** Inscreve-se em formações, responde a questionários e acompanha o seu progresso.
- **Gestor de Conteúdos:** Gere formações, questionários, notícias e consulta métricas.
- **Administrador:** Gere utilizadores, permissões e configurações da plataforma.

## Tecnologias

- **Frontend:** React
- **Backend:** Python com Flask
- **Base de Dados:** MySQL / SQL Server

---

## Como Executar o Projeto

Para correr o projeto em ambiente local de desenvolvimento, é necessário iniciar o **Backend (Flask)** e o **Frontend (React)** em dois terminais separados.

### Pré-requisitos

- [Python 3.10+](https://www.python.org/)
- [Node.js 18+](https://nodejs.org/) e `npm`

---

### 1. Backend (Flask)

No primeiro terminal, a partir da raiz do repositório:

```bash
# 1. Entrar na pasta do backend
cd src/backend

# 2. Criar o ambiente virtual (apenas na primeira configuração)
python -m venv venv

# 3. Ativar o ambiente virtual:
# Windows (PowerShell):
venv\Scripts\Activate.ps1
# Windows (CMD):
venv\Scripts\activate.bat
# Linux / macOS:
source venv/bin/activate

# 4. Instalar as dependências
pip install -r requirements.txt

# 5. Iniciar o servidor backend
python app.py
```

O servidor da API ficará em execução em:
- **Servidor:** `http://localhost:5000`
- **Endpoint de teste:** `http://localhost:5000/api/hello`

---

### 2. Frontend (React)

No segundo terminal, a partir da raiz do repositório:

```bash
# 1. Entrar na pasta do frontend
cd src/frontend

# 2. Instalar as dependências (apenas na primeira configuração)
npm install

# 3. Iniciar o servidor de desenvolvimento
npm start
```

A aplicação abrirá automaticamente no navegador em:
- **Aplicação:** `http://localhost:3000`

> **Nota:** O frontend possui a configuração de proxy direcionada para `http://localhost:5000`, permitindo a comunicação direta com os endpoints da API.

### Páginas públicas de informação

As páginas `/areas-de-saude`, `/noticias` e `/agenda` são públicas e não requerem sessão iniciada. O frontend está preparado para consumir:

| Endpoint | Campos esperados |
| --- | --- |
| `GET /api/public/health-areas` | `id`, `title`, `subtitle`, `description`, `icon` |
| `GET /api/public/news` | `id`, `title`, `description`, `author`, `news_date`, `healtharea_id` |
| `GET /api/public/activities` | `id`, `title`, `description`, `activity_datetime`, `url`, `healtharea_id`, `activity_type` |

Cada endpoint pode devolver uma lista JSON ou um objeto com a lista na propriedade `items`. `healtharea_title` pode ser incluído nas respostas de notícias e atividades para apresentar o nome da área associada.

O modelo `Activity` atual não tem um campo `activity_type`. Para distinguir webinars de workshops na agenda, o backend deve incluir esse valor na resposta. Sem ele, o frontend apresenta o rótulo genérico “Atividade”.

Estes endpoints ainda não estão implementados pelo backend. Até estarem disponíveis, o frontend apresenta conteúdo demonstrativo e informa quando não consegue carregar dados da API. A integração está preparada em `src/frontend/src/services/publicContent.js` e não requer autenticação.


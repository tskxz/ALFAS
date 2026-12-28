# ALFAS

Plataforma web de literacia em saúde desenvolvida para estudantes do ensino básico e secundário, professores e profissionais de saúde.

## Funcionalidades

- **Formações:** Webinars e workshops temáticos com vídeos e materiais de apoio.
- **Avaliação de Aprendizagem:** Questionários de diagnóstico inicial e final para medir a evolução do utilizador.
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

Para correr o projeto em ambiente local de desenvolvimento, é necessário iniciar o **Backend** e o **Frontend** em dois terminais separados.

### Pré-requisitos

- [Python 3.10+](https://www.python.org/)
- [Node.js 18+](https://nodejs.org/) e `npm`

---

### 1. Backend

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

Ao iniciar com `python app.py`, o backend aplica automaticamente as migrações pendentes antes de arrancar o servidor. Configure primeiro as credenciais e o nome da base de dados MySQL no ficheiro `.env`. Se a base de dados estiver indisponível ou uma migração falhar, o backend não inicia.

Para inserir os recursos, níveis e questionários de demonstração, depois de aplicar as migrações, execute noutro terminal a partir de `src/backend`:

```bash
python run_seeder.py
```

#### Migrações da base de dados

Sempre que alterar os modelos e precisar de atualizar o esquema da base de dados, execute os comandos a partir de `src/backend`:

```bash
flask --app app db migrate -m "Descrição da alteração"
```

Revise o ficheiro de migração criado em `migrations/versions/`. A migração será aplicada automaticamente na próxima inicialização do backend. Para aplicá-la manualmente:

```bash
flask --app app db upgrade
```

#### Testes do backend

Com o ambiente virtual ativado, execute a partir da raiz do repositório:

```bash
cd src/backend/tests
python -m unittest
```

---

### 2. Frontend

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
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

## API de gestão de respostas

As rotas abaixo exigem `Authorization: Bearer <token>` e o papel `Manager`, `Admin` ou `Administrator`. Todas devolvem JSON, exceto a remoção, que devolve `204 No Content`.

| Método e rota | Descrição | Pedido / resposta |
| --- | --- | --- |
| `POST /api/questions/{question_id}/answers` | Cria uma opção para uma pergunta existente. | Corpo: `{"answer":"Texto","correct":false,"qastate_id":1}`. Devolve `201` e `{"answer":{"id":1,"answer":"Texto","question_id":2,"correct":false,"qastate_id":1}}`. |
| `GET /api/questions/{question_id}/answers` | Lista as opções da pergunta por ID crescente. | Devolve `200` e `{"items":[{"id":1,"answer":"Texto","question_id":2,"correct":false,"qastate_id":1}]}`. |
| `GET /api/answers/{answer_id}` | Consulta uma opção por ID. | Devolve `200` e `{"answer":{...}}`. |
| `PATCH /api/answers/{answer_id}` | Atualiza um ou mais campos. | Corpo com qualquer subconjunto de `answer`, `correct` e `qastate_id`; devolve `200` e `{"answer":{...}}`. |
| `DELETE /api/answers/{answer_id}` | Remove uma opção. | Devolve `204 No Content`. |

`answer` tem de ser texto não vazio, `correct` tem de ser booleano JSON e `qastate_id` tem de identificar um estado existente. Erros de validação (incluindo estado inexistente) devolvem `400`; perguntas ou respostas inexistentes devolvem `404`; falta de autenticação devolve `401` e falta de papel autorizado devolve `403`.

**Integridade histórica:** quando existe pelo menos um resultado em `quiz_user` para o questionário da pergunta, as opções desse questionário ficam imutáveis: criar, editar ou remover uma opção devolve `409 Conflict`. O modelo atual guarda a nota e a data do resultado, mas não guarda as opções submetidas, pelo que alterações posteriores impediriam auditar de forma fiável a nota histórica.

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

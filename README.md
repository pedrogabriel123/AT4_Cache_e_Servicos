# API Backend com Cache Redis, SQLite e Docker Compose

Projeto de back-end desenvolvido em **Python (Flask)** utilizando **SQLite** como banco de dados relacional em disco, **Redis** como camada de cache em memória (padrão *Cache-Aside*) e orquestrado com **Docker Compose**.

## 📋 Sobre o Projeto

A aplicação gerencia duas entidades (**Usuários** e **Produtos**), aplicando persistência e recuperação em cache para otimizar o tempo de resposta das consultas:

- **Cache Hit (RAM):** Quando os dados já estão armazenados no Redis, o retorno é imediato.
- **Cache Miss (Disco):** Quando os dados não estão no Redis (ou expiraram após o TTL de 60 segundos), a API consulta o banco de dados **SQLite**, armazena o resultado no Redis e retorna ao cliente.
- **Invalidação de Cache:** Ao cadastrar um novo registro via `POST`, o dado é persistido no SQLite e o cache da respectiva entidade é removido do Redis para evitar dados desatualizados.

## 🛠️ Tecnologias Utilizadas

- **Python 3.12** & **Flask**
- **SQLite 3** (Persistência relacional em disco via volume Docker)
- **Redis** (Cache em memória RAM)
- **Docker** & **Docker Compose**

## 📁 Estrutura de Arquivos

```text
├── app.py              # Código da API Flask, conexão SQLite e lógica de cache Redis
├── compose.yaml        # Orquestração dos serviços (web e redis), healthcheck e volumes
├── Dockerfile          # Receita de build da imagem da aplicação Python
├── requirements.txt    # Dependências do projeto (flask e redis)
├── .gitignore          # Arquivos e diretórios ignorados no controle de versão
└── README.md           # Documentação do projeto
```

## 🚀 Como Executar o Projeto

### Pré-requisitos

- [Docker](https://docker.com) e [Docker Compose](https://docker.com) instalados na máquina.

### Passo a passo

1. Clone este repositório e acesse a pasta do projeto:

   ```bash
   git clone <URL_DO_SEU_REPOSITORIO>
   cd <NOME_DA_PASTA>
   ```

2. Suba os contêineres em segundo plano (todas as variáveis possuem valores padrão configurados no `compose.yaml`):

   ```bash
   docker compose up --build -d
   ```

3. Para encerrar a execução dos contêineres (mantendo os dados salvos nos volumes):

   ```bash
   docker compose down
   ```

   *(Caso deseje apagar também os volumes do SQLite e do Redis, utilize `docker compose down -v`).*

## 🧪 Rotas da API e Testes

A aplicação estará disponível em `http://localhost:8000`.

### 1. Entidade: Usuários (`/usuarios`)

- **Listar usuários (GET):** `http://localhost:8000/usuarios`
  - *1ª requisição:* Simula atraso de 2s na leitura do banco e retorna `"origem": "SQLITE - DISCO (Cache Miss)"`.
  - *Requisições seguintes (dentro de 60s):* Resposta imediata com `"origem": "REDIS - RAM (Cache Hit)"`.
- **Criar usuário (POST):** `http://localhost:8000/usuarios`
  - Corpo JSON (`id` é gerado automaticamente pelo SQLite):

    ```json
    {
      "nome": "Mariana Costa",
      "email": "mariana@email.com"
    }
    ```

### 2. Entidade: Produtos (`/produtos`)

- **Listar produtos (GET):** `http://localhost:8000/produtos`
- **Criar produto (POST):** `http://localhost:8000/produtos`
  - Corpo JSON (`id` é gerado automaticamente pelo SQLite):

    ```json
    {
      "nome": "Monitor 24 Polegadas",
      "preco": 890.00
    }
    ```

### 🔍 Inspecionando o Cache diretamente no Redis

Para visualizar as chaves salvas em memória dentro do contêiner do Redis:

```bash
docker compose exec redis redis-cli KEYS "*"
```

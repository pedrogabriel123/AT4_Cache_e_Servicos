import os
import json
import time
import sqlite3
import redis
from flask import Flask, jsonify, request

app = Flask(__name__)

# Garante que a pasta do banco SQLite exista
os.makedirs("data", exist_ok=True)
DB_PATH = "data/banco.db"

# Conexão com o Redis
cache = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    decode_responses=True
)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row # Permite converter linhas em dicionários
    return conn

def init_db():
    """Cria as tabelas e insere dados iniciais caso o banco esteja vazio."""
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                preco REAL NOT NULL
            )
        """)
        
        # Popula dados iniciais se estiver vazio
        if conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO usuarios (nome, email) VALUES (?, ?)",
                [("Ana Silva", "ana@email.com"), ("Carlos Souza", "carlos@email.com")]
            )
        if conn.execute("SELECT COUNT(*) FROM produtos").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO produtos (nome, preco) VALUES (?, ?)",
                [("Teclado Mecânico", 250.00), ("Mouse Gamer", 150.00)]
            )

# Inicializa o banco ao subir a aplicação
init_db()

# ==========================================
# ENTIDADE 1: USUÁRIOS (/usuarios)
# ==========================================
@app.route("/usuarios", methods=["GET"])
def listar_usuarios():
    chave_cache = "cache:usuarios"
    
    # 1. Tenta buscar na RAM (Redis)
    dados_em_cache = cache.get(chave_cache)
    if dados_em_cache:
        return jsonify({
            "origem": "REDIS - RAM (Cache Hit)",
            "dados": json.loads(dados_em_cache)
        })

    # 2. Não achou: busca no disco (SQLite) com atraso simulado
    time.sleep(2)
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM usuarios").fetchall()
        usuarios = [dict(row) for row in rows]
    
    # 3. Salva no Redis por 60 segundos e retorna
    cache.setex(chave_cache, 60, json.dumps(usuarios))
    
    return jsonify({
        "origem": "SQLITE - DISCO (Cache Miss)",
        "dados": usuarios
    })

@app.route("/usuarios", methods=["POST"])
def criar_usuario():
    dados = request.get_json()
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO usuarios (nome, email) VALUES (?, ?)",
            (dados["nome"], dados["email"])
        )
        novo_id = cursor.lastrowid
    
    # Invalida o cache antigo
    cache.delete("cache:usuarios")
    
    return jsonify({
        "mensagem": "Usuário salvo no SQLite e cache invalidado!",
        "usuario": {"id": novo_id, "nome": dados["nome"], "email": dados["email"]}
    }), 201


# ==========================================
# ENTIDADE 2: PRODUTOS (/produtos)
# ==========================================
@app.route("/produtos", methods=["GET"])
def listar_produtos():
    chave_cache = "cache:produtos"
    
    # 1. Tenta buscar na RAM (Redis)
    dados_em_cache = cache.get(chave_cache)
    if dados_em_cache:
        return jsonify({
            "origem": "REDIS - RAM (Cache Hit)",
            "dados": json.loads(dados_em_cache)
        })

    # 2. Não achou: busca no disco (SQLite) com atraso simulado
    time.sleep(2)
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM produtos").fetchall()
        produtos = [dict(row) for row in rows]
    
    # 3. Salva no Redis por 60 segundos e retorna
    cache.setex(chave_cache, 60, json.dumps(produtos))
    
    return jsonify({
        "origem": "SQLITE - DISCO (Cache Miss)",
        "dados": produtos
    })

@app.route("/produtos", methods=["POST"])
def criar_produto():
    dados = request.get_json()
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO produtos (nome, preco) VALUES (?, ?)",
            (dados["nome"], dados["preco"])
        )
        novo_id = cursor.lastrowid
    
    # Invalida o cache antigo
    cache.delete("cache:produtos")
    
    return jsonify({
        "mensagem": "Produto salvo no SQLite e cache invalidado!",
        "produto": {"id": novo_id, "nome": dados["nome"], "preco": dados["preco"]}
    }), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

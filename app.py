from flask import Flask, request, jsonify
import mysql.connector
from config import db_config
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # libera acesso para o Android

# Função para conectar ao banco
def get_db_connection():
    return mysql.connector.connect(**db_config)

# Rota inicial
@app.route("/")
def home():
    return jsonify({"msg": "API Bullying funcionando!"})

# Cadastro de usuário
@app.route("/cadastro", methods=["POST"])
def cadastro():
    data = request.json
    nome = data.get("nome")
    email = data.get("email")
    senha = data.get("senha")

    # Define tipo simples (com base no email)
    if "@aluno" in email:
        tipo = "ALUNO"
    elif "@professor" in email:
        tipo = "PROFESSOR"
    else:
        tipo = "USUARIO"

    conn = get_db_connection()
    cursor = conn.cursor()

    sql = "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (%s, %s, %s, %s)"
    cursor.execute(sql, (nome, email, senha, tipo))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"msg": "Usuário cadastrado com sucesso!"})

# Login de usuário
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    senha = data.get("senha")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    sql = "SELECT id, nome, email, tipo FROM usuarios WHERE email=%s AND senha=%s"
    cursor.execute(sql, (email, senha))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if user:
        return jsonify({
            "msg": "Login realizado com sucesso!",
            "user": user
        })
    else:
        return jsonify({"msg": "Credenciais inválidas"}), 401

# Criar relato
@app.route("/relato", methods=["POST"])
def criar_relato():
    data = request.json
    usuario_id = data.get("usuario_id")
    texto = data.get("texto")
    anonimo = data.get("anonimo", False)  # Default False se não enviado

    conn = get_db_connection()
    cursor = conn.cursor()

    sql = "INSERT INTO relatos (usuario_id, texto, anonimo) VALUES (%s, %s, %s)"
    cursor.execute(sql, (usuario_id, texto, anonimo))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"msg": "Relato enviado com sucesso!"})

# Listar relatos
@app.route("/relatos", methods=["GET"])
def listar_relatos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    sql = """
        SELECT r.id, r.texto, r.anonimo, 
               u.nome AS autor_nome, u.tipo 
        FROM relatos r
        JOIN usuarios u ON r.usuario_id = u.id
        ORDER BY r.id DESC
    """
    cursor.execute(sql)
    relatos = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(relatos)

if __name__ == "__main__":
    app.run(debug=True)

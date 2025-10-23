from flask import Flask, request, jsonify
import mysql.connector
from config import db_config
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Permite acesso externo (ex: app Android)

# ---------------------------
# Função para conectar ao banco
# ---------------------------
def get_db_connection():
    return mysql.connector.connect(**db_config)

# ---------------------------
# Rota inicial
# ---------------------------
@app.route("/")
def home():
    return jsonify({"msg": "API Sistema de Relatos funcionando!"})

@app.route("/testdb")
def test_db():
    try: 
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT NOW();")
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return jsonify({"msg": "Conexão bem-sucedida!", "hora_mysql": result[0].strftime("%Y-%m-%d %H:%M:%S")})
    except Exception as e:
        return jsonify({"erro": str(e)})

# ---------------------------
# Cadastro de ALUNO
# ---------------------------
@app.route("/cadastro/aluno", methods=["POST"])
def cadastro_aluno():
    data = request.json
    nome = data.get("nome")
    matricula = data.get("matricula")
    email = data.get("email")
    senha = data.get("senha")

    if not (nome and matricula and email and senha):
        return jsonify({"msg": "Campos obrigatórios faltando!"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    sql = """
        INSERT INTO Aluno (nome, matricula, email, senha)
        VALUES (%s, %s, %s, %s)
    """
    cursor.execute(sql, (nome, matricula, email, senha))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"msg": "Aluno cadastrado com sucesso!"})


# ---------------------------
# Cadastro de PROFESSOR/ADMIN
# ---------------------------
@app.route("/cadastro/professor", methods=["POST"])
def cadastro_professor():
    data = request.json
    nome = data.get("nome")
    cargo = data.get("cargo")
    email = data.get("email")
    senha = data.get("senha")

    if not (nome and cargo and email and senha):
        return jsonify({"msg": "Campos obrigatórios faltando!"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    sql = """
        INSERT INTO Professor_Administracao (nome, cargo, email, senha)
        VALUES (%s, %s, %s, %s)
    """
    cursor.execute(sql, (nome, cargo, email, senha))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"msg": "Professor/Administrador cadastrado com sucesso!"})


# ---------------------------
# Login (Aluno ou Professor)
# ---------------------------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    senha = data.get("senha")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Verifica em ambas as tabelas
    sql_aluno = "SELECT RA_aluno AS id, nome, email, 'ALUNO' AS tipo FROM Aluno WHERE email=%s AND senha=%s"
    sql_prof = "SELECT id_professor AS id, nome, email, 'PROFESSOR' AS tipo FROM Professor_Administracao WHERE email=%s AND senha=%s"

    cursor.execute(sql_aluno, (email, senha))
    user = cursor.fetchone()

    if not user:
        cursor.execute(sql_prof, (email, senha))
        user = cursor.fetchone()

    cursor.close()
    conn.close()

    if user:
        return jsonify({"msg": "Login realizado com sucesso!", "user": user})
    else:
        return jsonify({"msg": "Credenciais inválidas"}), 401


# ---------------------------
# Enviar Relato (somente Aluno)
# ---------------------------
@app.route("/relato", methods=["POST"])
def criar_relato():
    data = request.json
    fk_aluno = data.get("fk_aluno")
    descricao = data.get("descricao")
    anonimo = data.get("anonimo", False)

    if not fk_aluno or not descricao:
        return jsonify({"msg": "Campos obrigatórios faltando!"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    sql = """
        INSERT INTO Relato (descricao, data_envio, fk_aluno, anonimo)
        VALUES (%s, %s, %s, %s)
    """
    cursor.execute(sql, (descricao, datetime.now(), fk_aluno, anonimo))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"msg": "Relato enviado com sucesso!"})



# ---------------------------
# Consultar Relatos enviados (por aluno)
# ---------------------------
@app.route("/relatos/aluno/<int:ra_aluno>", methods=["GET"])
def listar_relatos_aluno(ra_aluno):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    sql = """
        SELECT 
            r.id_relato, 
            r.descricao, 
            r.data_envio, 
            r.anonimo,
            a.nome AS autor_nome
        FROM Relato r
        JOIN Aluno a ON r.fk_aluno = a.RA_aluno
        WHERE a.RA_aluno = %s
        ORDER BY r.data_envio DESC
    """
    cursor.execute(sql, (ra_aluno,))
    relatos = cursor.fetchall()

    # 🔁 Converte 0/1 em boolean
    for r in relatos:
        r["anonimo"] = bool(r["anonimo"])

    cursor.close()
    conn.close()

    return jsonify(relatos)


@app.route("/relatos", methods=["GET"])
def listar_todos_relatos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    sql = """
        SELECT 
            r.id_relato, 
            r.descricao, 
            r.data_envio, 
            r.anonimo,
            a.nome AS autor_nome
        FROM Relato r
        LEFT JOIN Aluno a ON r.fk_aluno = a.RA_aluno
        ORDER BY r.data_envio DESC
    """
    cursor.execute(sql)
    relatos = cursor.fetchall()

    # 🔁 Converte 0/1 em boolean
    for r in relatos:
        r["anonimo"] = bool(r["anonimo"])

    cursor.close()
    conn.close()

    return jsonify(relatos)


# ---------------------------
# Iniciar servidor Flask
# ---------------------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

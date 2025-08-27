import os
import json
import secrets
import datetime
from flask import Flask, request, jsonify

ARQUIVO_TOKENS = "tokens.json"
app_api = Flask(__name__)

# ---------------- FUNÇÕES DE TOKEN ----------------
def gerar_token(dias_validos=7):
    token = secrets.token_urlsafe(16)
    expiracao = datetime.datetime.now() + datetime.timedelta(days=dias_validos)

    if os.path.exists(ARQUIVO_TOKENS):
        with open(ARQUIVO_TOKENS, "r") as f:
            tokens = json.load(f)
    else:
        tokens = []

    tokens.append({"token": token, "expiracao": expiracao.isoformat()})
    with open(ARQUIVO_TOKENS, "w") as f:
        json.dump(tokens, f, indent=4)

    print("Token gerado:", token)
    print("Validade:", expiracao)
    return token

def listar_tokens():
    if not os.path.exists(ARQUIVO_TOKENS):
        return []
    with open(ARQUIVO_TOKENS, "r") as f:
        return json.load(f)

def revogar_token(token_para_remover):
    tokens = listar_tokens()
    tokens = [t for t in tokens if t["token"] != token_para_remover]
    with open(ARQUIVO_TOKENS, "w") as f:
        json.dump(tokens, f, indent=4)

# ---------------- ENDPOINTS ----------------
@app_api.route("/verificar_token", methods=["POST"])
def verificar_token():
    data = request.get_json()
    token_cliente = data.get("token")

    tokens = listar_tokens()
    for t in tokens:
        if t["token"] == token_cliente:
            if datetime.datetime.now() < datetime.datetime.fromisoformat(t["expiracao"]):
                return jsonify({"valido": True}), 200
            else:
                return jsonify({"valido": False, "mensagem": "Token expirado"}), 200

    return jsonify({"valido": False, "mensagem": "Token inválido"}), 200

# ---------------- EXECUÇÃO ----------------
if __name__ == "__main__":
    print("API rodando... Gere tokens usando gerar_token()")
    app_api.run(host="0.0.0.0", port=5000)

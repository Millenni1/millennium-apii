import os
import json
import secrets
import datetime
import tkinter as tk
from tkinter import ttk, messagebox

ARQUIVO_TOKENS = "tokens.json"

# ---------------- FUNÇÕES ----------------
def gerar_token(dias_validos=7):
    token = secrets.token_urlsafe(16)
    expiracao = datetime.datetime.now() + datetime.timedelta(days=dias_validos)

    tokens = listar_tokens()
    tokens.append({"token": token, "expiracao": expiracao.isoformat()})
    salvar_tokens(tokens)
    atualizar_lista()
    messagebox.showinfo("Token Gerado", f"Token: {token}\nValidade: {expiracao}")
    return token

def listar_tokens():
    if os.path.exists(ARQUIVO_TOKENS):
        with open(ARQUIVO_TOKENS, "r") as f:
            return json.load(f)
    return []

def salvar_tokens(tokens):
    with open(ARQUIVO_TOKENS, "w") as f:
        json.dump(tokens, f, indent=4)

def revogar_token(token):
    tokens = listar_tokens()
    tokens = [t for t in tokens if t["token"] != token]
    salvar_tokens(tokens)
    atualizar_lista()
    messagebox.showinfo("Revogado", f"Token {token} foi revogado.")

# ---------------- INTERFACE ----------------
def atualizar_lista():
    for i in tree.get_children():
        tree.delete(i)
    for t in listar_tokens():
        tree.insert("", "end", values=(t["token"], t["expiracao"]))

def gerar_novo():
    dias = int(entry_dias.get())
    gerar_token(dias)

def revogar_selecionado():
    sel = tree.selection()
    if sel:
        token = tree.item(sel[0])["values"][0]
        revogar_token(token)

app = tk.Tk()
app.title("Administração de Tokens")
app.geometry("700x400")

# Entrada de dias
frame_top = tk.Frame(app)
frame_top.pack(pady=10)
tk.Label(frame_top, text="Validade do token (dias):").pack(side=tk.LEFT)
entry_dias = tk.Entry(frame_top, width=5)
entry_dias.insert(0, "7")
entry_dias.pack(side=tk.LEFT, padx=5)
tk.Button(frame_top, text="Gerar Token", command=gerar_novo).pack(side=tk.LEFT, padx=5)
tk.Button(frame_top, text="Revogar Selecionado", command=revogar_selecionado).pack(side=tk.LEFT, padx=5)

# Tabela de tokens
cols = ("Token", "Validade")
tree = ttk.Treeview(app, columns=cols, show="headings")
for c in cols:
    tree.heading(c, text=c)
    tree.column(c, width=300)
tree.pack(fill=tk.BOTH, expand=True, pady=10)

atualizar_lista()
app.mainloop()

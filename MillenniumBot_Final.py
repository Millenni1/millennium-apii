import os
import time
import threading
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from datetime import datetime
from itertools import cycle
import requests

try:
    from PIL import Image, ImageTk, ImageEnhance
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

from flask import Flask, request, jsonify

# ---------------- CONFIGURAÇÃO ----------------
API_URL_LOCAL = "http://127.0.0.1:5000/verificar_token"
MEU_TOKEN = "millenniumfael"

# ---------------- API FLASK ----------------
app_api = Flask(__name__)

@app_api.route("/verificar_token", methods=["POST"])
def verificar_token():
    data = request.get_json()
    token = data.get("token")
    if token == MEU_TOKEN:
        return jsonify({"valido": True}), 200
    else:
        return jsonify({"valido": False}), 200

def rodar_api():
    app_api.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)

# ---------------- FUNÇÕES DE TOKEN ----------------
def verificar_token_api(token):
    try:
        for _ in range(5):  # tenta 5 vezes antes de falhar
            try:
                response = requests.post(API_URL_LOCAL, json={"token": token}, timeout=5)
                if response.status_code == 200:
                    return response.json().get("valido", False)
            except:
                time.sleep(1)
        messagebox.showerror("Erro", "Não foi possível conectar à API após várias tentativas.")
        return False
    except Exception as e:
        messagebox.showerror("Erro", f"Erro inesperado: {e}")
        return False

# ---------------- FUNÇÕES PRINCIPAIS ----------------
def tocar_som(frequencia=1000, duracao=150):
    try:
        import winsound
        winsound.Beep(frequencia, duracao)
    except:
        pass

def extrair_links_whatsapp(lista_linhas):
    return [linha.strip() for linha in lista_linhas if linha.strip().startswith("https://chat.whatsapp.com/")]

def remover_links_duplicados_e_limitar(lista_links):
    seen = set()
    resultados = []
    for link in lista_links:
        chave = link[:40]
        if chave not in seen:
            seen.add(chave)
            resultados.append(link)
    return resultados

def processar_arquivos_da_pasta(pasta_path, output_filepath):
    global progress_label, progressbar, app
    total_links = 0
    all_links = []
    for arquivo in os.listdir(pasta_path):
        if arquivo.lower().endswith(".txt"):
            caminho_arquivo = os.path.join(pasta_path, arquivo)
            with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                all_links += f.readlines()

    all_links = extrair_links_whatsapp(all_links)
    total_links = len(all_links)

    progress_label.config(text="Processando...")
    progressbar["maximum"] = len(all_links)
    progressbar["value"] = 0
    animar_barra()
    app.update_idletasks()

    resultados = remover_links_duplicados_e_limitar(all_links)

    with open(output_filepath, 'w', encoding='utf-8') as f:
        for i, link in enumerate(resultados):
            f.write(link[:40] + '\n')  # limita a 40 caracteres, sem espaços extras
            progressbar["value"] = i + 1
            app.update_idletasks()
            time.sleep(0.005)

    progress_label.config(text="Concluído!")
    tocar_som(frequencia=1200, duracao=200)
    mostrar_sucesso_personalizado(total_links, len(resultados), output_filepath)
    progressbar["value"] = 0
    progress_label.config(text="")

def escolher_pasta():
    os.makedirs("Conversas", exist_ok=True)
    folder_path = filedialog.askdirectory(
        initialdir=os.path.abspath("Conversas"),
        title="Selecione a pasta de arquivos de links"
    )
    if folder_path:
        entry_pasta.delete(0, tk.END)
        entry_pasta.insert(0, folder_path)

# ---------------- FUNÇÃO EXECUTAR ATUALIZADA COM TIMESTAMP ----------------
def executar():
    pasta_path = entry_pasta.get()
    if not pasta_path:
        messagebox.showwarning("Aviso", "Selecione a pasta de entrada!")
        return

    # Verifica token antes de processar
    if not verificar_token_api(MEU_TOKEN):
        messagebox.showerror("Acesso Negado", "Token inválido ou expirado.\nEntre em contato para obter acesso.")
        return

    os.makedirs("Resultados", exist_ok=True)
    # Cria nome do arquivo com timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_filepath = os.path.join("Resultados", f"Resultados_{timestamp}.txt")

    try:
        processar_arquivos_da_pasta(pasta_path, output_filepath)
    except Exception as e:
        messagebox.showerror("Erro", f"Ocorreu um erro ao processar os arquivos:\n{e}")

# ---------------- MENSAGEM FINAL ----------------
def mostrar_sucesso_personalizado(total_links, unique_count, output_filepath):
    janela = tk.Toplevel(app)
    janela.title("Sucesso")
    janela.geometry("540x260")
    janela.resizable(False, False)

    canvas_local = tk.Canvas(janela, width=540, height=260, highlightthickness=0)
    canvas_local.pack(fill="both", expand=True)

    if PIL_AVAILABLE and os.path.exists("mensagem_fundo.png"):
        img_bg = Image.open("mensagem_fundo.png").resize((540, 260))
        bg_img = ImageTk.PhotoImage(img_bg)
        canvas_local.create_image(0, 0, anchor="nw", image=bg_img)
        canvas_local.bg_img = bg_img
    else:
        canvas_local.config(bg="#0B0B0B")

    mensagem = f"✅ Links processados!\n\nTotal encontrados: {total_links}\nÚnicos salvos: {unique_count}\nArquivo: {output_filepath}"
    canvas_local.create_text(270, 130, text=mensagem, font=("Segoe UI", 13, "bold"),
                             fill="#FFFFFF", justify="center", width=500)

    def clicar_ok():
        tocar_som(frequencia=1500, duracao=150)
        janela.destroy()

    btn_ok = tk.Button(janela, text="OK", font=("Segoe UI", 12, "bold"),
                       bg="#00CC66", fg="#0B0B0B", activebackground="#009944",
                       relief="flat", width=16, height=1,
                       command=clicar_ok)
    canvas_local.create_window(270, 210, window=btn_ok)

    janela.grab_set()
    janela.focus_set()

# ---------------- ANIMAÇÃO ----------------
fade_cycle = cycle([0.7,0.8,0.9,1.0,1.1,1.2,1.1,1.0,0.9,0.8])
def animar_fundo():
    global canvas, original_bg
    if PIL_AVAILABLE and 'original_bg' in globals():
        factor = next(fade_cycle)
        enhancer = ImageEnhance.Brightness(original_bg)
        img_mod = enhancer.enhance(factor)
        bg_img_tk = ImageTk.PhotoImage(img_mod)
        canvas.create_image(0,0, anchor="nw", image=bg_img_tk)
        canvas.bg_img = bg_img_tk
    app.after(100, animar_fundo)

def animar_barra():
    colors = ["#00FFCC", "#FFFFFF", "#00CCFF", "#00FF88"]
    def piscar_barra(i=0):
        style.configure("green.Horizontal.TProgressbar", background=colors[i % len(colors)])
        app.after(400, lambda: piscar_barra(i+1))
    piscar_barra()

# ---------------- INTERFACE ----------------
def criar_interface():
    global app, entry_pasta, progressbar, progress_label, style, label_hora, canvas, original_bg

    app = tk.Tk()
    app.title("Millennium - Conexão Medellín")
    app.geometry("720x450")
    app.resizable(False, False)

    canvas = tk.Canvas(app, width=720, height=450, highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    if PIL_AVAILABLE and os.path.exists("fundo.png"):
        original_bg = Image.open("fundo.png").resize((720, 450))
        img_bg_tk = ImageTk.PhotoImage(original_bg)
        canvas.create_image(0, 0, anchor="nw", image=img_bg_tk)
        canvas.bg_img = img_bg_tk
        animar_fundo()
    else:
        canvas.config(bg="#0B0B0B")

    label_logo = tk.Label(app, text="Millennium", font=("Segoe UI", 30, "bold"),
                          fg="#FF3B3B", bg="#0B0B0B")
    canvas.create_window(360, 60, window=label_logo)

    label_subtitle = tk.Label(app, text="Conexão Medellín", font=("Segoe UI", 16),
                              fg="#FFFFFF", bg="#0B0B0B")
    canvas.create_window(360, 110, window=label_subtitle)

    frame_pasta = tk.Frame(app, bg="#1C1C1C", highlightbackground="#00FFCC", highlightthickness=2)
    canvas.create_window(360, 180, window=frame_pasta)

    entry_pasta = tk.Entry(frame_pasta, width=48, font=("Segoe UI", 12), relief="flat",
                             bg="#1C1C1C", fg="white", insertbackground="white")
    entry_pasta.pack(side=tk.LEFT, padx=10, pady=4)

    btn_escolher = tk.Button(frame_pasta, text="Escolher Pasta", command=escolher_pasta,
                             bg="#007ACC", fg="white", font=("Segoe UI", 11, "bold"),
                             activebackground="#00AAFF", relief="flat", padx=10)
    btn_escolher.pack(side=tk.LEFT, padx=5)

    progress_label = tk.Label(app, text="", font=("Segoe UI", 12), fg="#00FFCC", bg="#0B0B0B")
    canvas.create_window(360, 240, window=progress_label)

    style = ttk.Style()
    style.theme_use('clam')
    style.configure("green.Horizontal.TProgressbar",
                    troughcolor="#2A2A2A", bordercolor="#2A2A2A",
                    background="#00FFCC", lightcolor="#00FFCC", darkcolor="#009999")
    progressbar = ttk.Progressbar(app, style="green.Horizontal.TProgressbar",
                                  length=480, mode="determinate")
    canvas.create_window(360, 290, window=progressbar)

    btn_executar = tk.Button(app, text="Executar Script", command=executar,
                             bg="#99CCFF", fg="#0B0B0B", font=("Segoe UI", 14, "bold"),
                             activebackground="#77AAFF", relief="flat", width=16, height=1)
    canvas.create_window(360, 340, window=btn_executar)

    label_hora = tk.Label(app, font=("Segoe UI", 12), fg="#00FFCC", bg="#0B0B0B")
    label_hora.place(relx=1.0, rely=1.0, anchor="se", x=-15, y=-15)
    atualizar_hora()

    return app

def atualizar_hora():
    agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    label_hora.config(text=agora)
    app.after(1000, atualizar_hora)

# ---------------- EXECUÇÃO ----------------
if __name__ == "__main__":
    # 1️⃣ Rodar a API em background
    threading.Thread(target=rodar_api, daemon=True).start()
    time.sleep(2)  # espera a API subir

    # 2️⃣ Abrir a interface
    app = criar_interface()
    app.mainloop()

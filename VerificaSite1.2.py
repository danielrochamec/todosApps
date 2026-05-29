import requests
import tkinter as tk
from tkinter import messagebox, filedialog
import pandas as pd
import threading
import itertools
import json
import os
from concurrent.futures import ThreadPoolExecutor

pause_event = threading.Event()
pause_event.set()

parar_execucao = False
executor = None

total_encontradas = 0
urls_encontradas = []
lista_palavras = []

lock = threading.Lock()


# ==============================
# CHECKPOINT
# ==============================
def salvar_checkpoint(indice, total):
    dados = {
        "indice": indice,
        "total": total,
        "urls": urls_encontradas
    }
    with open("checkpoint.json", "w") as f:
        json.dump(dados, f)


def carregar_checkpoint():
    global urls_encontradas

    if os.path.exists("checkpoint.json"):
        with open("checkpoint.json", "r") as f:
            dados = json.load(f)
            urls_encontradas = dados.get("urls", [])
            return dados
    return None


# ==============================
# DETECTOR INTELIGENTE
# ==============================
def verificar_url(url):
    if parar_execucao:
        return None

    try:
        response = requests.get(
            url,
            timeout=5,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        if response.status_code >= 500:
            return None

        html = response.text.lower()

        categorias = {
            "APOSTAS": ["casino", "slot", "slots", "bet", "betting", "jackpot", "777", "cassino", "aposta"],
            "FINANCEIRO": ["forex", "trading", "invest", "crypto", "bitcoin", "broker"],
            "ECOMMERCE": ["cart", "checkout", "shop", "store", "product", "comprar"],
            "ADULTO": ["porn", "xxx", "sex", "adult"],
        }

        for categoria, palavras in categorias.items():
            for palavra in palavras:
                if palavra in html:
                    return categoria

        return "OUTROS"

    except:
        return None


# ==============================
# GERADORES
# ==============================
def gerar_combinacoes(caracteres, tamanho):
    for combinacao in itertools.product(caracteres, repeat=tamanho):
        yield combinacao


def filtrar_palavras(lista, min_len, max_len):
    for palavra in lista:
        tamanho = len(palavra)
        if (min_len is None or tamanho >= min_len) and \
           (max_len is None or tamanho <= max_len):
            yield palavra


def gerar_lista_palavras():
    min_len = entrada_tam_min.get()
    max_len = entrada_tam_max.get()

    min_len = int(min_len) if min_len.isdigit() else None
    max_len = int(max_len) if max_len.isdigit() else None

    palavras_filtradas = filtrar_palavras(lista_palavras, min_len, max_len)

    for palavra in palavras_filtradas:
        yield (palavra,)


# ==============================
# CARREGAR LISTA
# ==============================
def carregar_lista():
    global lista_palavras
    file_path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
    if file_path:
        with open(file_path, "r", encoding="utf-8") as f:
            lista_palavras = [linha.strip() for linha in f if linha.strip()]
        messagebox.showinfo("Sucesso", f"{len(lista_palavras)} palavras carregadas!")


# ==============================
# PROCESSAMENTO
# ==============================
def processar_url(url_final):
    global total_encontradas

    if parar_execucao:
        return

    categoria = verificar_url(url_final)

    if categoria:
        with lock:
            total_encontradas += 1
            urls_encontradas.append((url_final, categoria))

        janela.after(0, atualizar_contador)
        janela.after(0, lambda: (
            resultado_texto.insert(tk.END, f"[{categoria}] {url_final}\n"),
            resultado_texto.see(tk.END)
        ))


# ==============================
# BACKGROUND
# ==============================
def background_verificacao():
    global total_encontradas, urls_encontradas, executor, parar_execucao

    parar_execucao = False

    url_base = entrada_url.get()

    if "{n}" not in url_base:
        messagebox.showerror("Erro", "A URL base deve conter {n}")
        return

    resultado_texto.delete("1.0", tk.END)

    tipo = var_tipo.get()

    numeros_inicio = entrada_num_inicio.get()
    numeros_fim = entrada_num_fim.get()

    letras_inicio = entrada_letra_inicio.get().lower()
    letras_fim = entrada_letra_fim.get().lower()

    caracteres = []

    if tipo in ["Numeros", "Ambos"] and numeros_inicio and numeros_fim:
        for i in range(int(numeros_inicio), int(numeros_fim) + 1):
            caracteres.append(str(i))

    if tipo in ["Letras", "Ambos"] and letras_inicio and letras_fim:
        for c in range(ord(letras_inicio), ord(letras_fim) + 1):
            caracteres.append(chr(c))

    if tipo != "Lista" and not caracteres:
        messagebox.showerror("Erro", "Defina valores válidos.")
        return

    quantidade_n = url_base.count("{n}")

    indice_inicial = 0

    if var_continuar.get():
        checkpoint = carregar_checkpoint()
        if checkpoint:
            indice_inicial = checkpoint["indice"]
            total_encontradas = checkpoint["total"]
            atualizar_contador()

            resultado_texto.insert(tk.END, f"🔁 Retomando do ponto {indice_inicial}\n")
        else:
            total_encontradas = 0
            urls_encontradas = []
    else:
        total_encontradas = 0
        urls_encontradas = []

        if os.path.exists("checkpoint.json"):
            os.remove("checkpoint.json")

        resultado_texto.insert(tk.END, "🆕 Nova pesquisa iniciada\n")

    resultado_texto.insert(tk.END, "Iniciando pesquisa...\n")

    if tipo == "Lista":
        combinacoes = gerar_lista_palavras()
    else:
        combinacoes = gerar_combinacoes(caracteres, quantidade_n)

    max_threads = int(entrada_threads.get())
    executor = ThreadPoolExecutor(max_workers=max_threads)

    for i, combinacao in enumerate(combinacoes):

        if parar_execucao:
            break

        if i < indice_inicial:
            continue

        pause_event.wait()

        url_final = url_base

        if tipo == "Lista":
            url_final = url_base.replace("{n}", combinacao[0])
        else:
            for valor in combinacao:
                url_final = url_final.replace("{n}", valor, 1)

        janela.after(0, lambda u=url_final: (
            resultado_texto.insert(tk.END, f"Testando: {u}\n"),
            resultado_texto.see(tk.END)
        ))

        executor.submit(processar_url, url_final)

        if i % 50 == 0:
            salvar_checkpoint(i, total_encontradas)

    executor.shutdown(wait=True)

    def finalizar():
        resultado_texto.insert(tk.END, "\n--- FINALIZADO ---\n")
        messagebox.showinfo("Concluído", f"Pesquisa finalizada!\nURLs encontradas: {total_encontradas}")

    janela.after(0, finalizar)


# ==============================
# CONTADOR
# ==============================
def atualizar_contador():
    contador_label.config(text=f"URLs Encontradas: {total_encontradas}")


# ==============================
# FECHAR
# ==============================
def ao_fechar():
    global parar_execucao, executor

    parar_execucao = True
    pause_event.set()

    if executor:
        executor.shutdown(wait=False)

    janela.destroy()


# ==============================
# BOTÕES
# ==============================
def iniciar():
    threading.Thread(target=background_verificacao).start()


def pausar():
    pause_event.clear()


def retomar():
    pause_event.set()


def salvar_excel():
    if not urls_encontradas:
        messagebox.showwarning("Aviso", "Nenhuma URL encontrada.")
        return

    file_path = filedialog.asksaveasfilename(defaultextension=".xlsx")
    if file_path:
        df = pd.DataFrame(urls_encontradas, columns=["URL", "Categoria"])
        df.to_excel(file_path, index=False)
        messagebox.showinfo("Sucesso", "Arquivo salvo!")


# ==============================
# INTERFACE
# ==============================
janela = tk.Tk()
janela.title("Scanner Inteligente 🚀")

janela.protocol("WM_DELETE_WINDOW", ao_fechar)

tk.Label(janela, text="URL base (use {n}):").grid(row=0, column=0)
entrada_url = tk.Entry(janela, width=50)
entrada_url.grid(row=0, column=1, columnspan=4)

tk.Label(janela, text="Número Inicial:").grid(row=1, column=0)
entrada_num_inicio = tk.Entry(janela, width=10)
entrada_num_inicio.grid(row=1, column=1)

tk.Label(janela, text="Número Final:").grid(row=2, column=0)
entrada_num_fim = tk.Entry(janela, width=10)
entrada_num_fim.grid(row=2, column=1)

tk.Label(janela, text="Letra Inicial:").grid(row=1, column=2)
entrada_letra_inicio = tk.Entry(janela, width=5)
entrada_letra_inicio.grid(row=1, column=3)

tk.Label(janela, text="Letra Final:").grid(row=2, column=2)
entrada_letra_fim = tk.Entry(janela, width=5)
entrada_letra_fim.grid(row=2, column=3)

tk.Label(janela, text="Tam. min:").grid(row=1, column=4)
entrada_tam_min = tk.Entry(janela, width=5)
entrada_tam_min.grid(row=1, column=5)

tk.Label(janela, text="Tam. max:").grid(row=2, column=4)
entrada_tam_max = tk.Entry(janela, width=5)
entrada_tam_max.grid(row=2, column=5)

tk.Label(janela, text="Threads:").grid(row=3, column=4)
entrada_threads = tk.Entry(janela, width=5)
entrada_threads.insert(0, "20")
entrada_threads.grid(row=3, column=5)

var_tipo = tk.StringVar(value="Numeros")

tk.Radiobutton(janela, text="Numeros", variable=var_tipo, value="Numeros").grid(row=3, column=0)
tk.Radiobutton(janela, text="Letras", variable=var_tipo, value="Letras").grid(row=3, column=1)
tk.Radiobutton(janela, text="Ambos", variable=var_tipo, value="Ambos").grid(row=3, column=2)
tk.Radiobutton(janela, text="Lista", variable=var_tipo, value="Lista").grid(row=3, column=3)

tk.Button(janela, text="Iniciar", command=iniciar).grid(row=4, column=0)
tk.Button(janela, text="Pausar", command=pausar).grid(row=4, column=1)
tk.Button(janela, text="Retomar", command=retomar).grid(row=4, column=2)
tk.Button(janela, text="Salvar Excel", command=salvar_excel).grid(row=4, column=3)
tk.Button(janela, text="Carregar Lista", command=carregar_lista).grid(row=4, column=4)

var_continuar = tk.BooleanVar(value=True)
tk.Checkbutton(janela, text="Continuar de onde parou", variable=var_continuar)\
    .grid(row=5, column=0, columnspan=2)

contador_label = tk.Label(janela, text="URLs Encontradas: 0", font=("Arial", 12, "bold"))
contador_label.grid(row=6, column=0, columnspan=6)

resultado_texto = tk.Text(janela, height=20, width=110)
resultado_texto.grid(row=7, column=0, columnspan=6)

scroll = tk.Scrollbar(janela, command=resultado_texto.yview)
scroll.grid(row=7, column=6, sticky='ns')
resultado_texto.config(yscrollcommand=scroll.set)

janela.mainloop()
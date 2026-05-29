import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import pandas as pd
import re
import os

# =========================
# VARIÁVEIS GLOBAIS
# =========================

arquivo_banco = ""
df_banco = None
urls_novas = []

# =========================
# NORMALIZAR URL
# =========================

def normalizar_url(url):
    if pd.isna(url):
        return ""

    url = str(url).strip().lower()

    # Remove http:// e https://
    url = re.sub(r'^https?://', '', url)

    # Remove www.
    url = re.sub(r'^www\.', '', url)

    # Remove barra final
    url = url.rstrip('/')

    return url

# =========================
# CARREGAR PLANILHA
# =========================

def carregar_planilha():
    global arquivo_banco
    global df_banco

    arquivo = filedialog.askopenfilename(
        title="Selecionar Banco de Dados",
        filetypes=[("Excel", "*.xlsx"), ("CSV", "*.csv")]
    )

    if not arquivo:
        return

    try:

        # Lê arquivo
        if arquivo.endswith(".csv"):
            df = pd.read_csv(arquivo)
        else:
            df = pd.read_excel(arquivo)

        # Verifica se tem pelo menos uma coluna
        if len(df.columns) == 0:
            messagebox.showerror(
                "Erro",
                "A planilha está vazia."
            )
            return

        # Pega automaticamente a primeira coluna
        primeira_coluna = df.columns[0]

        # Renomeia internamente para URL
        df = df.rename(columns={primeira_coluna: 'URL'})

        # Normaliza URLs
        df['URL'] = df['URL'].astype(str).apply(normalizar_url)

        # Remove vazios
        df = df[df['URL'] != ""]

        # Remove duplicadas já existentes
        df = df.drop_duplicates(subset=['URL'])

        arquivo_banco = arquivo
        df_banco = df

        label_status.config(
            text=f"Banco carregado: {os.path.basename(arquivo)}"
        )

        messagebox.showinfo(
            "Sucesso",
            f"Banco carregado com {len(df_banco)} URLs"
        )

    except Exception as e:
        messagebox.showerror("Erro", str(e))

# =========================
# COMPARAR URLS
# =========================

def comparar_urls():
    global urls_novas

    if df_banco is None:
        messagebox.showwarning(
            "Aviso",
            "Carregue uma planilha primeiro"
        )
        return

    texto = entrada_urls.get("1.0", tk.END)

    urls_digitadas = texto.splitlines()

    urls_digitadas = [
        normalizar_url(url)
        for url in urls_digitadas
        if normalizar_url(url) != ""
    ]

    urls_banco = set(df_banco['URL'])

    existentes = []
    novas = []

    for url in urls_digitadas:

        if url in urls_banco:
            existentes.append(url)
        else:
            novas.append(url)

    # Remove duplicadas internas
    novas = list(dict.fromkeys(novas))
    existentes = list(dict.fromkeys(existentes))

    urls_novas = novas

    resultado.delete("1.0", tk.END)

    resultado.insert(tk.END, "===== JÁ EXISTEM =====\n\n")

    for url in existentes:
        resultado.insert(tk.END, f"{url}\n")

    resultado.insert(tk.END, "\n\n===== NOVAS URLS =====\n\n")

    for url in novas:
        resultado.insert(tk.END, f"{url}\n")

    resultado.insert(
        tk.END,
        f"\n\nTotal existentes: {len(existentes)}"
    )

    resultado.insert(
        tk.END,
        f"\nTotal novas: {len(novas)}"
    )

# =========================
# SALVAR NOVAS URLS
# =========================

def salvar_novas_urls():
    global df_banco

    if not urls_novas:
        messagebox.showwarning(
            "Aviso",
            "Nenhuma URL nova para salvar"
        )
        return

    try:

        novo_df = pd.DataFrame({
            'URL': urls_novas
        })

        df_banco = pd.concat(
            [df_banco, novo_df],
            ignore_index=True
        )

        # Remove duplicadas
        df_banco = df_banco.drop_duplicates(subset=['URL'])

        # Salva
        if arquivo_banco.endswith(".csv"):
            df_banco.to_csv(arquivo_banco, index=False)
        else:
            df_banco.to_excel(arquivo_banco, index=False)

        messagebox.showinfo(
            "Sucesso",
            f"{len(urls_novas)} URLs adicionadas ao banco"
        )

    except Exception as e:
        messagebox.showerror("Erro", str(e))

# =========================
# LIMPAR CAMPOS
# =========================

def limpar_tela():

    entrada_urls.delete("1.0", tk.END)
    resultado.delete("1.0", tk.END)

# =========================
# INTERFACE
# =========================

janela = tk.Tk()
janela.title("Comparador de URLs")
janela.geometry("950x750")
janela.configure(bg="#f0f0f0")

# =========================
# TÍTULO
# =========================

titulo = tk.Label(
    janela,
    text="Comparador de URLs com Banco em Planilha",
    font=("Arial", 18, "bold"),
    bg="#f0f0f0"
)

titulo.pack(pady=15)

# =========================
# BOTÃO BANCO
# =========================

btn_banco = tk.Button(
    janela,
    text="Selecionar Planilha Banco",
    command=carregar_planilha,
    width=30,
    height=2,
    bg="#2196F3",
    fg="white",
    font=("Arial", 10, "bold")
)

btn_banco.pack(pady=10)

# =========================
# STATUS
# =========================

label_status = tk.Label(
    janela,
    text="Nenhum banco carregado",
    fg="blue",
    bg="#f0f0f0",
    font=("Arial", 10)
)

label_status.pack()

# =========================
# TEXTO
# =========================

label_entrada = tk.Label(
    janela,
    text="Cole as URLs abaixo (1 por linha):",
    font=("Arial", 11),
    bg="#f0f0f0"
)

label_entrada.pack(pady=10)

# =========================
# ÁREA URLS
# =========================

entrada_urls = scrolledtext.ScrolledText(
    janela,
    width=110,
    height=15,
    font=("Consolas", 10)
)

entrada_urls.pack(pady=10)

# =========================
# FRAME BOTÕES
# =========================

frame_botoes = tk.Frame(janela, bg="#f0f0f0")
frame_botoes.pack(pady=10)

# =========================
# BOTÃO COMPARAR
# =========================

btn_comparar = tk.Button(
    frame_botoes,
    text="Comparar URLs",
    command=comparar_urls,
    width=25,
    height=2,
    bg="#4CAF50",
    fg="white",
    font=("Arial", 10, "bold")
)

btn_comparar.grid(row=0, column=0, padx=10)

# =========================
# BOTÃO LIMPAR
# =========================

btn_limpar = tk.Button(
    frame_botoes,
    text="Limpar Tela",
    command=limpar_tela,
    width=20,
    height=2,
    bg="#FF9800",
    fg="white",
    font=("Arial", 10, "bold")
)

btn_limpar.grid(row=0, column=1, padx=10)

# =========================
# RESULTADO
# =========================

resultado = scrolledtext.ScrolledText(
    janela,
    width=110,
    height=18,
    font=("Consolas", 10)
)

resultado.pack(pady=10)

# =========================
# BOTÃO SALVAR
# =========================

btn_salvar = tk.Button(
    janela,
    text="Salvar Novas URLs no Banco",
    command=salvar_novas_urls,
    width=35,
    height=2,
    bg="#673AB7",
    fg="white",
    font=("Arial", 10, "bold")
)

btn_salvar.pack(pady=15)

# =========================
# LOOP
# =========================

janela.mainloop()
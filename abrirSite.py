import tkinter as tk
from tkinter import messagebox
import webbrowser
import time
import os
import requests
from bs4 import BeautifulSoup

def get_chrome():
    paths = [
        "C:/Program Files/Google/Chrome/Application/chrome.exe",
        "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"
    ]

    for path in paths:
        if os.path.exists(path):
            webbrowser.register(
                'chrome',
                None,
                webbrowser.BackgroundBrowser(path)
            )
            return webbrowser.get('chrome')

    return webbrowser

def format_url(url):
    url = url.strip()

    if not url:
        return None

    if not url.startswith("http"):
        return "https://" + url

    return url

def pegar_info_site(url):
    try:
        resposta = requests.get(url, timeout=10, allow_redirects=True)

        url_final = resposta.url

        soup = BeautifulSoup(resposta.text, "html.parser")

        titulo = soup.title.string.strip() if soup.title else "Sem título"

        return url_final, titulo

    except Exception as e:
        return "Erro", str(e)

def abrir_urls():

    resultado_box.delete(1.0, tk.END)

    browser = get_chrome()

    urls = text_area.get("1.0", tk.END).split("\n")

    urls_formatadas = [
        format_url(u)
        for u in urls
        if format_url(u)
    ]

    if not urls_formatadas:
        messagebox.showwarning("Aviso", "Nenhuma URL válida!")
        return

    for url in urls_formatadas:

        browser.open_new_tab(url)

        url_final, titulo = pegar_info_site(url)

        resultado_box.insert(
            tk.END,
            f"URL digitada: {url}\n"
        )

        resultado_box.insert(
            tk.END,
            f"Redirecionou para: {url_final}\n"
        )

        resultado_box.insert(
            tk.END,
            f"Título: {titulo}\n"
        )

        resultado_box.insert(
            tk.END,
            "-" * 60 + "\n"
        )

        app.update()

        time.sleep(0.3)

    messagebox.showinfo(
        "Sucesso",
        f"{len(urls_formatadas)} URLs abertas!"
    )

# =========================
# INTERFACE
# =========================

app = tk.Tk()
app.title("Abridor Inteligente de URLs")
app.geometry("700x600")

label = tk.Label(
    app,
    text="Cole suas URLs (uma por linha):"
)

label.pack(pady=10)

text_area = tk.Text(
    app,
    height=10,
    width=70
)

text_area.pack(pady=5)

btn_abrir = tk.Button(
    app,
    text="Abrir URLs",
    command=abrir_urls
)

btn_abrir.pack(pady=10)

resultado_label = tk.Label(
    app,
    text="Resultados:"
)

resultado_label.pack()

resultado_box = tk.Text(
    app,
    height=20,
    width=85
)

resultado_box.pack(pady=5)

app.mainloop()
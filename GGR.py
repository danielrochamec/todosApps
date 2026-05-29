import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
from datetime import datetime

class GGRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculadora Especialista GGR Brasil - Apostas Quota Fixa")
        self.root.geometry("800x600")
        
        # Estilo
        style = ttk.Style()
        style.configure("TNotebook.Tab", padding=[10, 5])
        
        # Notebook (Abas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill="both", padx=10, pady=10)
        
        # Aba 1: Calculadora
        self.tab_calc = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_calc, text="Calculadora GGR")
        self.setup_calc_tab()
        
        # Aba 2: Documentação e Regras
        self.tab_doc = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_doc, text="Documentação Legal")
        self.setup_doc_tab()
        
        # Aba 3: Histórico / Salvar
        self.tab_save = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_save, text="Exportar Dados")
        self.setup_save_tab()
        
        # Variáveis de Dados
        self.resultado_atual = None

    def setup_calc_tab(self):
        frame = ttk.LabelFrame(self.tab_calc, text="Dados de Entrada (Valores em R$)", padding=20)
        frame.pack(fill="x", padx=20, pady=10)
        
        # Inputs
        fields = [
            ("Apostas em Dinheiro Real:", "money"),
            ("Apostas em Bônus/Recompensas:", "bonus"),
            ("Total de Prêmios Pagos:", "prizes"),
            ("IR Retido sobre Prêmios:", "tax")
        ]
        
        self.entries = {}
        for i, (label, key) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky="w", pady=5)
            entry = ttk.Entry(frame, width=30)
            entry.insert(0, "0.00")
            entry.grid(row=i, column=1, padx=10, pady=5)
            self.entries[key] = entry
            
        # Ano de Referência
        ttk.Label(frame, text="Ano de Referência:").grid(row=4, column=0, sticky="w", pady=5)
        self.year_var = tk.StringVar(value="2026")
        year_combo = ttk.Combobox(frame, textvariable=self.year_var, values=["2025", "2026", "2027", "2028"], width=27)
        year_combo.grid(row=4, column=1, padx=10, pady=5)
        
        # Botão Calcular
        btn_calc = ttk.Button(self.tab_calc, text="CALCULAR GGR E TRIBUTOS", command=self.executar_calculo)
        btn_calc.pack(pady=10)
        
        # Resultados
        self.result_text = tk.Text(self.tab_calc, height=12, width=70, state="disabled", font=("Courier", 10))
        self.result_text.pack(padx=20, pady=10)

    def setup_doc_tab(self):
        text_area = tk.Text(self.tab_doc, wrap="word", padx=20, pady=20)
        text_area.pack(expand=True, fill="both")
        
        doc_content = """REGULAMENTAÇÃO GGR BRASIL (MAIO 2026)

1. LEI 14.790/2023:
- Define a modalidade de quota fixa.
- Estabelece a base de cálculo como o produto da arrecadação menos prêmios e IR.

2. LEI COMPLEMENTAR 224/2025:
- Elevou a alíquota para 13% em 2026.
- Progressão: 14% (2027) e 15% (2028).

3. NOTA TÉCNICA 229/2025/MF:
- Esclarece que bônus e recompensas integram a base de cálculo (GGR) quando utilizados em apostas.
- Veda bônus de boas-vindas condicionados a depósitos sem aposta prévia.

4. TRIBUTAÇÃO DO APOSTADOR:
- 15% de IR sobre prêmios líquidos que excedam a faixa de isenção.
- O cálculo da empresa deve considerar o valor bruto do prêmio para dedução.

COMO USAR ESTE APP:
- Insira os valores brutos reportados pelo operador.
- O sistema calculará se o imposto pago está correto conforme a alíquota do ano selecionado.
"""
        text_area.insert("1.0", doc_content)
        text_area.config(state="disabled")

    def setup_save_tab(self):
        frame = ttk.Frame(self.tab_save, padding=40)
        frame.pack(expand=True)
        
        ttk.Label(frame, text="Exportar resultados para conferência oficial", font=("Arial", 12, "bold")).pack(pady=10)
        ttk.Button(frame, text="SALVAR EM EXCEL (.xlsx)", command=self.salvar_excel, width=30).pack(pady=20)
        
        self.lbl_status = ttk.Label(frame, text="Aguardando cálculo...", foreground="gray")
        self.lbl_status.pack()

    def executar_calculo(self):
        try:
            money = float(self.entries["money"].get())
            bonus = float(self.entries["bonus"].get())
            prizes = float(self.entries["prizes"].get())
            tax = float(self.entries["tax"].get())
            year = int(self.year_var.get())
            
            # Lógica
            aliquotas = {2025: 0.12, 2026: 0.13, 2027: 0.14, 2028: 0.15}
            aliq = aliquotas.get(year, 0.15)
            
            arrecadacao = money + bonus
            ggr = arrecadacao - prizes - tax
            imposto = ggr * aliq
            lucro = ggr - imposto
            
            self.resultado_atual = {
                "Data": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "Ano Ref": year,
                "Apostas Dinheiro": money,
                "Apostas Bônus": bonus,
                "Arrecadação Total": arrecadacao,
                "Prêmios Pagos": prizes,
                "IR s/ Prêmios": tax,
                "GGR (Base)": ggr,
                "Alíquota": f"{aliq*100}%",
                "Imposto Devido": imposto,
                "Lucro Operacional": lucro
            }
            
            # Exibir
            self.result_text.config(state="normal")
            self.result_text.delete("1.0", tk.END)
            res_str = f"""--- RESULTADO DA VERIFICAÇÃO GGR ({year}) ---
Data: {self.resultado_atual['Data']}

ARRECADAÇÃO TOTAL:  R$ {arrecadacao:,.2f}
(-) Prêmios Pagos:  R$ {prizes:,.2f}
(-) IR s/ Prêmios:  R$ {tax:,.2f}

GGR (BASE DE CÁLCULO): R$ {ggr:,.2f}

ALÍQUOTA APLICÁVEL: {aliq*100}%
IMPOSTO A PAGAR:    R$ {imposto:,.2f}

LUCRO OP. BRUTO:    R$ {lucro:,.2f}
---------------------------------------------
"""
            self.result_text.insert("1.0", res_str)
            self.result_text.config(state="disabled")
            self.lbl_status.config(text="Cálculo realizado com sucesso!", foreground="green")
            
        except ValueError:
            messagebox.showerror("Erro", "Por favor, insira apenas números válidos nos campos.")

    def salvar_excel(self):
        if not self.resultado_atual:
            messagebox.showwarning("Aviso", "Realize um cálculo antes de exportar.")
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile=f"Relatorio_GGR_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
        )
        
        if file_path:
            try:
                df = pd.DataFrame([self.resultado_atual])
                df.to_excel(file_path, index=False)
                messagebox.showinfo("Sucesso", f"Arquivo salvo com sucesso em:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao salvar arquivo: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = GGRApp(root)
    root.mainloop()

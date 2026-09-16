import ctypes
import tkinter as tk
from tkinter import messagebox
import tkinter as tk


def perguntar_documentos():

    root = tk.Tk()

    root.withdraw()

    # deixa na frente
    root.attributes("-topmost", True)

    root.update()

    resposta = messagebox.askyesno(
        "Documentos Word",
        "Deseja criar os documentos no fim da automação?",
        parent=root,
    )

    root.destroy()

    if resposta:
        print(" ❔Criar words no fim? Resposta: Sim")
    else:
        print(" ❔Criar words no fim? Resposta: Não")

    return resposta


def perguntar_executar_no_servicenow():

    ctypes.windll.shcore.SetProcessDpiAwareness(2)

    resultado = None

    def selecionar(valor):
        nonlocal resultado
        resultado = valor
        janela.destroy()
        root.destroy()

    def bloquear_fechar():
        pass

    root = tk.Tk()
    root.withdraw()

    janela = tk.Toplevel(root)
    janela.title("ServiceNow")
    janela.resizable(False, False)

    janela.protocol("WM_DELETE_WINDOW", bloquear_fechar)

    largura = 520
    altura = 160

    janela.update_idletasks()

    largura_tela = janela.winfo_screenwidth()
    altura_tela = janela.winfo_screenheight()

    x = (largura_tela - largura) // 2
    y = (altura_tela - altura) // 2

    janela.geometry(f"{largura}x{altura}+{x}+{y}")

    tk.Label(janela, text="Qual ação quer fazer no ServiceNow?", pady=20).pack()

    # variável compartilhada do grupo
    opcao = tk.StringVar(value="")

    frame = tk.Frame(janela)
    frame.pack()

    tk.Radiobutton(
        frame,
        text="Adicionar cenários",
        variable=opcao,
        value="Adicionar cenários",
        indicatoron=0,
        width=18,
        command=lambda: selecionar("Adicionar cenários"),
    ).pack(side="left", padx=5)

    tk.Radiobutton(
        frame,
        text="Deixar pronto",
        variable=opcao,
        value="Deixar pronto",
        indicatoron=0,
        width=15,
        command=lambda: selecionar("Deixar pronto"),
    ).pack(side="left", padx=5)

    tk.Radiobutton(
        frame,
        text="Executar",
        variable=opcao,
        value="Executar",
        indicatoron=0,
        width=15,
        command=lambda: selecionar("Executar"),
    ).pack(side="left", padx=5)

    janela.after(10, janela.deiconify)
    janela.lift()
    janela.focus_force()

    root.mainloop()

    print(f" ❔Qual ação quer fazer no ServiceNow? Resposta: {resultado}")

    return resultado

def perguntar_apos_erro_no_step():

    root = tk.Tk()

    root.withdraw()

    # deixa na frente
    root.attributes("-topmost", True)

    root.update()

    resposta = messagebox.askyesno(
        "Cenários de teste",
        "Após o erro você seguiu nos testes?",
        parent=root,
    )

    root.destroy()

    return resposta
import tkinter as tk
from tkinter import filedialog
import pandas as pd
from pathlib import Path



class Planilha:
    def __init__(self):
        try:
            self.file_path = ""
        except Exception as e:
            print("Erro em tarefas/tratar_planilha/__init__:", e)

    def selecionar_planilha(self):
        print(" 📥Por favor, selecione o arquivo excel...")

        root = None

        try:

            root = tk.Tk()

            root.withdraw()

            root.attributes("-topmost", True)

            root.update()

            self.file_path = filedialog.askopenfilename(
                parent=root,
                title="Selecione um arquivo",
                filetypes=[("Arquivos Excel", "*.xlsx *.xls")],
            )

            # =========================
            # CANCELADO PELO USUÁRIO
            # =========================

            if not self.file_path:

                print(" 📢Arquivo Excel não selecionado")

                return False

            # =========================
            # VALIDA EXTENSÃO
            # =========================

            if not self.file_path.lower().endswith((".xlsx", ".xls")):

                print("\n ❌O arquivo precisa ser .xlsx ou .xls")
                print(" 📢Fluxo encerrado")

                return False

            nome_arquivo = Path(self.file_path).name

            print(f" ℹ️Arquivo Excel selecionado: {nome_arquivo}")

            return True

        except Exception as e:

            print(
                "Erro em tarefas/tratar_planilha/selecionar_planilha:",
                e
            )

            return False

        finally:

            if root:
                root.destroy()

    def tratar_casos_testes(self, planilha):
        try:
            if not self.file_path:
                raise Exception("Arquivo não selecionado")

            df = pd.read_excel(self.file_path, sheet_name=planilha, engine="openpyxl")

            df.columns = df.columns.str.strip()

            casos_testes = ["ID", "Passo", "Resultado esperado"]

            df_cenarios = df[casos_testes].copy()

            # remove linhas totalmente vazias
            df_cenarios = df_cenarios.dropna(how="all")

            # garante consistência de tipo
            df_cenarios["ID"] = df_cenarios["ID"].ffill().astype("Int64")

            # 🔥 tratamento correto de multiline
            df_cenarios["Passo"] = (
                df_cenarios["Passo"]
                .fillna("")
                .astype(str)
                .str.replace("\r", "")
                .str.strip()
            )

            df_cenarios["Resultado esperado"] = (
                df_cenarios["Resultado esperado"]
                .fillna("")
                .astype(str)
                .str.replace("\r", "")
                .str.strip()
            )

            # remove linhas vazias de verdade
            df_cenarios = df_cenarios[
                ~(
                    df_cenarios["Passo"].eq("")
                    & df_cenarios["Resultado esperado"].eq("")
                )
            ]

            print(" ✅Cenários tratados com sucesso")

            return df, df_cenarios

        except Exception as e:
            print("Erro em tarefas/tratar_planilha/tratar_casos_testes:", e)

    def tratar_titulo(self, planilha):
        try:
            if not self.file_path:
                raise Exception("Arquivo não selecionado")

            # abre em modo leitura segura
            df = pd.read_excel(self.file_path, sheet_name=planilha, engine="openpyxl")

            df.columns = df.columns.str.strip()

            titulo = ["ID", "Funcionalidade", "Caso de teste", "Card no ServiceNow"]

            df_descricao = df[titulo].copy()
            df_descricao = df_descricao.dropna(how="all")
            df_descricao["ID"] = df_descricao["ID"].ffill()
            df_descricao["Card no ServiceNow"] = df_descricao[
                "Card no ServiceNow"
            ].ffill()
            df_descricao["ID"] = df_descricao["ID"].ffill().astype("int64")

            df_descricao = df_descricao.apply(
                lambda col: col.apply(lambda x: x.strip() if isinstance(x, str) else x)
            )

            print(" ✅Títulos tratados com sucesso")

            return df, df_descricao
        except Exception as e:
            print("Erro em tarefas/tratar_planilha/tratar_dados:", e)

    def tratar_tabela(self, planilha):
        df = pd.read_excel(self.file_path, sheet_name=planilha)
        df.columns = df.columns.str.strip()

        colunas = [
            "Caso de teste",
            "Card no ServiceNow",
        ]

        df_tabela = df[colunas].copy()
        df_tabela = df_tabela.dropna(how="all")
        df_tabela = df_tabela.apply(
            lambda col: col.apply(lambda x: x.strip() if isinstance(x, str) else x)
        )

        return df, df_tabela

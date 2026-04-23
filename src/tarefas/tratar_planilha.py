import os
import tkinter as tk
from tkinter import filedialog
import pandas as pd


class Planilha:
    def __init__(self):
        try:
            self.file_path = ""
        except Exception as e:
            print("Erro em tarefas/tratar_planilha/__init__:", e)

    def selecionar_planilha(self):
        print("⚫Excel")
        print(" 📥Por favor. selecione o arquivo excel...")

        root = None

        try:
            root = tk.Tk()
            root.withdraw()

            self.file_path = filedialog.askopenfilename(
                title="Selecione um arquivo",
                filetypes=[("Arquivos Excel", "*.xlsx *.xls")],
            )

            # 🔥 usuário cancelou
            if not self.file_path:
                print(" ➡️Nenhum arquivo selecionado.")
                return None

            # 🔥 valida extensão
            if not self.file_path.lower().endswith((".xlsx", ".xls")):
                print("❌O arquivo precisa ser do tipo .xlsx ou .xls.")
                return None

            print(f" ➡️Arquivo Excel selecionado: {self.file_path}")

            return self.file_path
        except Exception as e:
            print("Erro em tarefas/tratar_planilha/selecionar_planilha:", e)
            return None

        finally:
            # Garante fechamento do Tkinter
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

            print(" ✅Cenários tratados")

            return df, df_cenarios

        except Exception as e:
            print("Erro em tarefas/tratar_planilha/tratar_casos_testes:", e)

    def tratar_titulo(self, planilha):
        try:
            # print(" ⏳Tratando títulos de testes...")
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

            print(" ✅Títulos tratados")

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

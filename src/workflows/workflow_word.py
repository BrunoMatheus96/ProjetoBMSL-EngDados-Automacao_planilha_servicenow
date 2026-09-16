from src.tarefas.tratar_planilha import Planilha
from src.tarefas.criar_words import Word
from watermark import watermark
import traceback


class FluxoWord:

    def __init__(self, aba, projeto):
        self.nome_aba = aba
        self.projeto = projeto

    def fluxo_planilha_word(self):

        try:

            print(watermark(" Bruno Leite - Chave:G7E4"))

            # =========================
            # PLANILHA
            # =========================

            print("⚫Planilha")
            p = Planilha()

            arquivo_selecionado = p.selecionar_planilha()

            if not arquivo_selecionado:
                print(" 📢Fluxo encerrado")
                return

            _, df_descricao = p.tratar_titulo(self.nome_aba)

            _, df_cenarios = p.tratar_casos_testes(self.nome_aba)

            p.df_descricao = df_descricao
            p.df_cenarios = df_cenarios

            self.planilha = p

            # =========================
            # WORD
            # =========================
            print("\n⚫Words")
            word = Word(self.nome_aba, self.projeto)

            word.planilha = self.planilha

            word.caminho = self.caminho
            word.dados = self.dados

            word.fluxo_planilha_words()

        except Exception:

            print("❌ ERRO NO FLUXO WORD:")
            traceback.print_exc()

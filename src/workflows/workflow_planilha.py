from src.tarefas.tratar_planilha import Planilha
from src.tarefas.acessar_servicenow import ServiceNow
from src.tarefas.adicionar_testes import Cenarios_Testes
from src.tarefas.criar_words import Word
from watermark import watermark
import traceback


class FluxoPlanilha:
    def __init__(self, url, aba, projeto):
        self.url = url
        self.nome_aba = aba
        self.projeto = projeto

    def fluxo_planilha_servicenow(self):
        try:
            print(watermark("Criador do projeto: Bruno Leite - Chave:G7E4"))

            p = Planilha()
            p.selecionar_planilha()

            _, df_descricao = p.tratar_titulo(self.nome_aba)
            _, df_cenarios = p.tratar_casos_testes(self.nome_aba)

            p.df_descricao = df_descricao
            p.df_cenarios = df_cenarios

            self.planilha = p

            service = ServiceNow(self.url, p, self.projeto)

            service.set_dados(df_descricao, df_cenarios)

            service.abrir_servicenow()
            service.verificar_projeto()
            service.encontrar_historias()

            testes = Cenarios_Testes(service, self.nome_aba)
            testes.criar_cenarios()

            service.encerrar_edge()

        except Exception as e:
            print("❌ ERRO NO FLUXO:")
            traceback.print_exc()

    def fluxo_planilha_words(self):
        try:
            word = Word(self.url, self.nome_aba, self.projeto)

            word.planilha = self.planilha

            word.caminho = self.caminho
            word.dados = self.dados

            word.fluxo_planilha_words()

        except Exception as e:
            print("Erro no fluxo_planilha_words:", e)

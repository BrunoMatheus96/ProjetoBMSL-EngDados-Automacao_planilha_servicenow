from src.tarefas.tratar_planilha import Planilha
from src.tarefas.acessar_servicenow import ServiceNow
from src.tarefas.adicionar_testes import Cenarios_Testes
from src.tarefas.criar_words import Word
from watermark import watermark
import traceback
from src.tarefas.perguntar_processos import (
    perguntar_executar_no_servicenow,
    perguntar_documentos,
)


class FluxoServiceNow:
    def __init__(self, url, aba, projeto):
        self.url = url
        self.nome_aba = aba
        self.projeto = projeto
        self.criar_words = False
        self.planilha = None

    def fluxo_planilha_servicenow(self):

        print(watermark(" Bruno Leite - Chave:G7E4"))

        print("⚫Perguntas antes de começar")
        executar_no_servicenow = perguntar_executar_no_servicenow()
        self.criar_words = perguntar_documentos()

        print("\n⚫Planilha")
        p = Planilha()

        arquivo_selecionado = p.selecionar_planilha()

        if not arquivo_selecionado:
            return

        _, df_descricao = p.tratar_titulo(self.nome_aba)

        _, df_cenarios = p.tratar_casos_testes(self.nome_aba)

        p.df_descricao = df_descricao
        p.df_cenarios = df_cenarios

        self.planilha = p

        print("\n⚫Browser/ServiceNow")
        service = ServiceNow(self.url, p, self.projeto)

        service.set_dados(df_descricao, df_cenarios)

        service.abrir_servicenow()

        service.verificar_projeto()

        service.encontrar_historias()

        print("\n⚫Cenários de testes")
        testes = Cenarios_Testes(service, self.nome_aba, self.caminho, executar_no_servicenow)

        testes.criar_cenarios()

        service.encerrar_edge()

    def criar_documentos(self):

        print("\n⚫Words")

        # fluxo abortado antes da planilha
        if not self.planilha:

            print(" 📢Nenhuma planilha carregada")
            print(" 📢Fluxo Word cancelado")

            return

        # usuário escolheu não criar
        if not self.criar_words:

            print(" ℹ️Criação de documentos negada pelo usuário")

            return

        try:

            print(" 📢Iniciando criação dos documentos...")

            word = Word(self.nome_aba, self.projeto)

            word.planilha = self.planilha
            word.caminho = self.caminho
            word.dados = self.dados

            word.fluxo_planilha_words()

        except Exception:

            print(" ❌ERRO AO CRIAR DOCUMENTOS")

            traceback.print_exc()

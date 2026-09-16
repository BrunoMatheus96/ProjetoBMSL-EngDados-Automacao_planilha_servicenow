from pathlib import Path
from docx import Document
import re

from src.uteis.tratativas import padronizar_texto


def ler_documentos(caminho):

    documentos = []

    for arquivo in Path(caminho).glob("*.docx"):

        try:
            doc = Document(arquivo)

        except Exception as e:
            print(f"❌ Erro no arquivo: {arquivo.name}")
            print(e)
            continue

        dados = {}

        for tabela in doc.tables:
            for linha in tabela.rows:

                if len(linha.cells) < 2:
                    continue

                chave = padronizar_texto(linha.cells[0].text)
                valor = linha.cells[1].text.strip()

                dados[chave] = valor

        nome_arquivo = arquivo.stem.replace("Documento de teste - ", "")

        documentos.append(
            {
                "arquivo": nome_arquivo,
                "dados": dados,
            }
        )

    return documentos


def tratar_words(caminho):

    documentos = ler_documentos(caminho)

    resultados = []

    for item in documentos:

        nome = item["arquivo"]
        dados = item["dados"]

        status_teste = dados.get(padronizar_texto("Status do Teste"), "")

        historia = dados.get(padronizar_texto("História"), "")

        detalhe = dados.get(padronizar_texto("Detalhe da ocorrência"), "")

        passos_coluna = dados.get(
            padronizar_texto("Passo(s) da ocorrência"),
            "",
        ).strip()

        status_padrao = padronizar_texto(status_teste)

        is_sucesso = status_padrao in (
            "sucesso",
            "passou",
            "aprovado",
            "ok",
        )

        if passos_coluna:
            passos = passos_coluna

        else:
            passos_encontrados = re.findall(
                r"passo\s+(\d+)",
                detalhe,
                flags=re.IGNORECASE,
            )

            passos = ", ".join(passos_encontrados)

        resultado = {
            "historia": historia,
            "arquivo": nome,
            "status": status_teste,
        }

        if not is_sucesso:
            resultado["passos"] = passos

        resultados.append(resultado)
    return resultados

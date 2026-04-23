import os
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import pandas as pd
from docx.shared import Cm
from docx.enum.table import WD_TABLE_ALIGNMENT


class Word:
    def __init__(self, url, aba, projeto):
        self.url = url
        self.nome_aba = aba
        self.projeto = projeto
        self.planilha = None
        self.caminho = None
        self.dados = None

    def fluxo_planilha_words(self):
        try:
            print("\n⚫Documentos Word")
            print(" ⏳Criando documentos word...")

            p = self.planilha
            if not p:
                raise Exception("Planilha não carregada.")

            df_descricao = p.df_descricao
            df_cenarios = p.df_cenarios

            os.makedirs(self.caminho, exist_ok=True)

            for _, row in df_descricao.iterrows():

                id_caso = int(row["ID"])
                funcionalidade = row["Funcionalidade"]
                caso_teste = row["Caso de teste"]
                card = row["Card no ServiceNow"]

                nome_arquivo = f"Documento de teste - TC{id_caso}_{funcionalidade}_{caso_teste}.docx"
                caminho = os.path.join(self.caminho, nome_arquivo)

                if os.path.exists(caminho):
                    print(f" 📢{nome_arquivo} já foi criado")
                    continue

                doc = Document()

                # =========================
                # HEADER
                # =========================
                section = doc.sections[0]
                header = section.header
                header_para = header.paragraphs[0]

                run1 = header_para.add_run()
                run1.add_picture("src/uteis/imagens/minsait.png", width=Inches(2.20))

                header_para.add_run(" " * 30)

                run2 = header_para.add_run()
                run2.add_picture("src/uteis/imagens/petrobras.png", width=Inches(2.10))

                title = header.add_paragraph()
                t = title.add_run("\nDocumento de Evidência")
                t.bold = True
                t.font.size = Pt(20)
                title.alignment = WD_ALIGN_PARAGRAPH.CENTER

                line_para = header.add_paragraph()
                run = line_para.add_run("_" * 100)
                run.bold = True
                line_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

                # =========================
                # TABELA
                # =========================
                table = doc.add_table(rows=0, cols=2)
                table.style = "Table Grid"
                table.autofit = False
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                table.width = Cm(20)

                # colunas
                table.columns[0].width = Cm(4)
                table.columns[1].width = Cm(10)

                # dados obrigatórios da linha
                base_info = {
                    "História": card,
                    "Caso de teste": f"CARD {card} - TC {id_caso}_{funcionalidade}_{caso_teste}",
                }

                # adiciona na tabela
                for chave, valor in base_info.items():
                    row_cells = table.add_row().cells
                    row_cells[0].text = str(chave)
                    row_cells[1].text = str(valor)

                # extras opcionais
                if self.dados:
                    for chave, valor in self.dados.items():
                        row_cells = table.add_row().cells
                        row_cells[0].text = str(chave)
                        row_cells[1].text = str(valor)

                # =========================
                # QUEBRA DE PÁGINA
                # =========================
                doc.add_page_break()

                # =========================
                # STEPS
                # =========================
                doc.add_heading("Steps do Teste", level=1)

                df_steps = df_cenarios[df_cenarios["ID"] == id_caso]

                contador = 1

                for _, step in df_steps.iterrows():

                    passo = str(step["Passo"]) if pd.notna(step["Passo"]) else ""
                    resultado = (
                        str(step["Resultado esperado"])
                        if pd.notna(step["Resultado esperado"])
                        else ""
                    )

                    if passo:
                        p = doc.add_paragraph()
                        p.add_run(f"Passo {contador}:\n").bold = True
                        p.add_run(passo)

                    if resultado:
                        p = doc.add_paragraph()
                        p.add_run("Resultado esperado:\n").bold = True
                        p.add_run(resultado)

                    contador += 1

                doc.save(caminho)
                print(f" ✅Documento criado: {nome_arquivo}")

        except Exception as e:
            print("Erro no fluxo_planilha_words:", e)

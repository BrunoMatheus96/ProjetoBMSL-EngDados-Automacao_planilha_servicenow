import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from src.drivers.edge_driver import acessar_edge


class ServiceNow:
    def __init__(self, url_servicenow: str, planilha, projeto_servicenow):
        if not url_servicenow:
            raise ValueError("URL do ServiceNow não pode ser vazia")

        self.url_servicenow = url_servicenow
        self.planilha = planilha
        self.projeto_servicenow = projeto_servicenow
        self.driver = None

    def set_dados(self, df_descricao, df_cenarios):
        self.df_descricao = df_descricao
        self.df_cenarios = df_cenarios

    def preparar_cenarios(self):
        try:
            df_titulo = self.df_descricao
            df_cenarios = self.df_cenarios

            df_titulo = df_titulo.dropna(subset=["ID", "Card no ServiceNow"])
            df_cenarios = df_cenarios.dropna(subset=["ID"])

            estrutura = {}

            # 🔥 loop principal (iterrows percorre linha a linha) :contentReference[oaicite:0]{index=0}
            for _, row in df_titulo.iterrows():
                card = row["Card no ServiceNow"]
                id_ = row["ID"]
                titulo = row["Caso de teste"]

                # filtra cenários daquele ID
                cenarios = df_cenarios[df_cenarios["ID"] == id_]

                passos = []
                for _, c in cenarios.iterrows():
                    passos.append(
                        {"passo": c["Passo"], "resultado": c["Resultado esperado"]}
                    )

                item = {"id": id_, "titulo": titulo, "passos": passos}

                # monta estrutura final
                if card not in estrutura:
                    estrutura[card] = []

                estrutura[card].append(item)

            return estrutura

        except Exception as e:
            print("Erro em preparar_cenarios no adicionar_testes.py:", e)
            return []

    def abrir_servicenow(self):
        try:
            print("\n⚫Browser")
            print(" ⏳Acessando ServiceNow...")

            if self.driver is None:
                self.driver = acessar_edge()

            self.driver.maximize_window()

            # Fecha aba extra se existir
            if len(self.driver.window_handles) > 1:
                self.driver.switch_to.window(self.driver.window_handles[0])
                self.driver.close()

            self.driver.switch_to.window(self.driver.window_handles[0])
            self.driver.get(self.url_servicenow)

            wait = WebDriverWait(self.driver, 10)

            try:
                print(" ⏳Verificando seleção de conta...")
                # 👉 tenta encontrar o tile do email Petrobras
                email_tile = wait.until(
                    EC.presence_of_element_located(
                        (
                            By.XPATH,
                            "//div[@data-test-id[contains(., '@petrobras.com.br')]]",
                        )
                    )
                )

                print(" ✅Conta Petrobras encontrada, clicando...")
                email_tile.click()

                time.sleep(2)

            except:
                print(" ℹ️Conta Petrobras já logada")

            print(" ⏳Carregando ServiceNow...")
            self.driver.get(
                "https://petrobras.service-now.com/sn_safe_$safe_board.do#/teamSprintTracking"
            )

            time.sleep(2)

        except Exception as e:
            print("Erro em abrir_servicenow:", e)

    def verificar_projeto(self):
        wait = WebDriverWait(self.driver, 20)

        try:
            print(" ⏳Verificando projeto...")

            # 1. PEGAR PROJETO ATUAL
            projeto_elemento = wait.until(
                EC.presence_of_element_located((By.ID, "s2id_sub-context-filter"))
            )

            projeto_atual = projeto_elemento.text.strip()

            print(f" ➡️Projeto atual: {projeto_atual}")

            # 2. SE FOR DIFERENTE → TROCAR
            if self.projeto_servicenow.casefold() not in projeto_atual.casefold():

                print(" ⏳Trocando projeto atual...")

                # abre dropdown
                seta = wait.until(
                    EC.element_to_be_clickable((By.ID, "s2id_sub-context-filter"))
                )
                seta.click()

                opcao = wait.until(
                    EC.element_to_be_clickable(
                        (
                            By.XPATH,
                            f"//li//div[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{self.projeto_servicenow.lower()}')]",
                        )
                    )
                )

                opcao.click()

                # 3. ESPERA TEXTO MUDAR DE VERDADE
                wait.until(
                    lambda d: self.projeto_servicenow.casefold()
                    in d.find_element(By.ID, "s2id_sub-context-filter").text.casefold()
                )

                # 4. PEGA NOVO VALOR
                novo_projeto = self.driver.find_element(
                    By.ID, "s2id_sub-context-filter"
                ).text.strip()

                print(f" ✅Projeto alterado para: {novo_projeto}")

            else:
                print(" ✅Projeto já está correto")

        except Exception as e:
            print("Erro em verificar_projeto no adicionar_testes.py:", e)

    def encontrar_historias(self):
        driver = self.driver
        wait = WebDriverWait(driver, 15)

        try:
            # print(" ⏳Carregando...")

            # ESPERA REAL
            wait.until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )

            # ESPERA ELEMENTO REAL
            wait.until(lambda d: d.execute_script("""
                return document.querySelectorAll('div.task-number').length > 0
            """))

            # print(" ✅Sprint carregada")
            time.sleep(5)

            # PEGAR STS

            elementos = driver.find_elements(By.CSS_SELECTOR, "div.task-number a")

            # print(" ➡️Total de histórias no ServiceNow:", len(elementos))

            # SALVAR EM LISTA
            lista_sts = []

            for e in elementos:
                lista_sts.append(e.text)

            # print(" ➡️Lista de STS:", lista_sts)

            return lista_sts

        except Exception as e:
            print("Erro em encontrar_historias no adicionar_testes.py:", repr(e))

    def encerrar_edge(self):
        try:
            self.driver.quit()
        except Exception as e:
            print("Erro ao encerrar o Edge:", e)

from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import pandas as pd
from selenium.webdriver.common.keys import Keys

from src.tarefas.checkbox import selecionar_checkbox
from src.tarefas.botoes import clicar_botao_pronto
from src.tarefas.executar_cenarios import executar_cenarios
from src.tarefas.tratar_words import tratar_words
from selenium.common.exceptions import TimeoutException


class Cenarios_Testes:
    def __init__(self, servicenow, aba, caminho, executar_no_servicenow=None):
        self.servicenow = servicenow
        self.planilha = servicenow.planilha
        self.aba = aba
        self.wait = WebDriverWait(self.servicenow.driver, 10)
        self.driver = self.servicenow.driver
        self.executar_no_servicenow = executar_no_servicenow
        self.caminho = caminho

    def obter_tcs_existentes(self):

        print(f" 📢Verificando existência de cenários nas STS...")

        self.driver.switch_to.default_content()

        ids_existentes = set()

        n = 1

        while True:

            time.sleep(2)

            elementos = self.driver.find_elements(By.XPATH, "//span[contains(.,'TC')]")

            if not elementos:

                print(f"    ⚠️Nenhum TC cadastrado até o momento na página {n}")

            else:

                for el in elementos:

                    texto = el.text.strip().upper()

                    if not texto.startswith("TC"):
                        continue

                    try:

                        numero = int(texto.split("_")[0].replace("TC", "").strip())

                        ids_existentes.add(numero)

                    except Exception as e:

                        print(f" ❌Erro em obter_tcs_existentes: {e}")

            n = n + 1

            # tenta avançar para a próxima página
            if not self.proxima_pagina_servicenow():
                break

        # terminou todas as páginas
        self.primeira_pagina_servicenow()

        return ids_existentes

    def proxima_pagina_servicenow(self):
        paginacao = self.driver.find_elements(
            By.XPATH, "//li[contains(@class,'pagination-next')]"
        )

        if not paginacao:
            return False

        paginacao = paginacao[-1]

        classe = paginacao.get_attribute("class")

        if "disable" in classe:
            return False

        try:
            print("\n   📢Indo para próxima página...")

            # self.driver.execute_script("arguments[0].click();", paginacao)
            paginacao.click()

            time.sleep(3)

            return True

        except Exception as e:
            print(f" ❌Não clicou: {e}")

    def primeira_pagina_servicenow(self):

        self.driver.switch_to.default_content()

        try:
            paginacao = self.driver.find_elements(
                By.XPATH, "//li[contains(@class,'pagination-first')]"
            )

            # 🔥 proteção contra lista vazia
            if not paginacao:
                return False

            botao = paginacao[-1]

            self.driver.execute_script(
                "arguments[0].scrollIntoView({block:'center'});", botao
            )

            time.sleep(1)

            try:
                botao.click()
            except Exception:
                self.driver.execute_script("arguments[0].click();", botao)

            time.sleep(3)

            return True

        except Exception as e:
            print(f" ❌Erro ao voltar para primeira página: {e}")
            return False

    # ================================
    # IFRAME
    # ================================
    def entrar_iframe_modal(self):

        self.driver.switch_to.default_content()

        iframes = self.wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "iframe"))
        )

        for iframe in iframes:
            self.driver.switch_to.frame(iframe)

            if self.driver.find_elements(
                By.ID, "sn_test_management_test_version.short_description"
            ):
                return

            self.driver.switch_to.default_content()

        raise Exception(" iframe não encontrado")

    # ================================
    # ADICIONAR STEP
    # ================================
    def clicar_adicionar_etapa(self):
        self.entrar_iframe_modal()

        add_step = self.wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//a[contains(@class,'add_step_label ng-binding') and contains (., 'Adicionar Etapa')]",
                )
            )
        )

        time.sleep(1)
        add_step.click()

    # ================================
    # PEGAR CAMPO ATIVO REAL
    # ================================
    def pegar_campo_ativo(self):
        return self.wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "textarea:focus"))
        )

    # ================================
    # LIMPAR COMO USUÁRIO (IMPORTANTE)
    # ================================
    def limpar_campo(self, campo):
        campo.click()
        time.sleep(0.1)

        # simula delete real (resolve overwrite)
        for _ in range(200):
            campo.send_keys(Keys.BACKSPACE)

    # ================================
    # ESCREVER STEP CORRETO
    # ================================
    def escrever_step(self, texto):

        textareas_antes = self.driver.find_elements(By.CSS_SELECTOR, "textarea")

        campo = self.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "textarea:focus"))
        )

        self.driver.execute_script("arguments[0].scrollIntoView(true);", campo)
        campo.click()

        # 🔥 escreve texto com quebra real
        self.driver.execute_script(
            """
            const el = arguments[0];
            const value = arguments[1];

            el.value = value;

            el.dispatchEvent(new Event('input', { bubbles: true }));
            el.dispatchEvent(new Event('change', { bubbles: true }));
        """,
            campo,
            texto,
        )

        self.wait.until(lambda d: campo.get_attribute("value") == texto)

        campo.send_keys(Keys.ENTER)

        self.wait.until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "textarea"))
            > len(textareas_antes)
        )

        self.wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "textarea:focus"))
        )

        time.sleep(0.15)

    # ================================
    # STEPS POR CASO
    # ================================
    def adicionar_steps_por_id(self, df_cenario):
        df = df_cenario.copy()

        contador = 1

        for _, row in df.iterrows():

            passo = str(row["Passo"]) if pd.notna(row["Passo"]) else ""
            resultado = (
                str(row["Resultado esperado"])
                if pd.notna(row["Resultado esperado"])
                else ""
            )

            if passo:
                self.escrever_step(f"Passo {contador}: \n{passo}")

            if resultado:
                self.escrever_step(f"Resultado esperado: \n{resultado}")

            contador += 1

    def fechar_modal(self):

        # Sai do iframe (OBRIGATÓRIO)
        self.driver.switch_to.default_content()

        botao = self.wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[.//span[contains(text(),'Fechar o Formulário')]]")
            )
        )

        self.driver.execute_script("arguments[0].click();", botao)

    def fechar_todos_modais(self):

        print("  📢Verificando se há modais abertos...")

        self.driver.switch_to.default_content()
        while True:

            botoes = self.driver.find_elements(
                By.XPATH, "//button[.//span[contains(text(),'Fechar o Formulário')]]"
            )
            # nenhum modal restante
            if not botoes:

                print("   ✅Todos os modais fechados com sucesso")
                break

            try:

                for botao in botoes:

                    if botao.is_displayed():

                        self.driver.execute_script("arguments[0].click();", botao)

                        time.sleep(1)

            except Exception as e:

                print(f"   ❌Erro ao fechar modal: {e}")

                break

    def sprint_vazio(self):

        try:

            WebDriverWait(self.driver, 5).until(
                EC.visibility_of_element_located(
                    (By.XPATH, "//h1[contains(., 'Não há nenhum sprint atual')]")
                )
            )

            return True

        except TimeoutException:

            return False

    # ================================
    # FLUXO PRINCIPAL
    # ================================
    def processar_cenario(self, botao, titulo, df_cenario):

        self.driver.execute_script("arguments[0].click();", botao)

        self.entrar_iframe_modal()

        campo = self.wait.until(
            EC.element_to_be_clickable(
                (By.ID, "sn_test_management_test_version.short_description")
            )
        )

        campo.clear()
        campo.send_keys(titulo)

        criar = self.wait.until(EC.element_to_be_clickable((By.ID, "create_steps")))
        criar.click()

        # self.wait.until(EC.staleness_of(criar))

        time.sleep(1.5)
        self.clicar_adicionar_etapa()
        time.sleep(0.5)
        self.adicionar_steps_por_id(df_cenario)
        selecionar_checkbox(self.driver)
        time.sleep(0.5)

        if self.executar_no_servicenow != "Adicionar cenários":
            clicar_botao_pronto(self.driver)

        time.sleep(0.5)

        self.fechar_modal()
        self.driver.switch_to.default_content()

        print("     ✅Cenário criado com sucesso\n")

        return titulo, botao

    # ================================
    # MAIN
    # ================================
    def criar_cenarios(self):

        cenarios_criados_por_sts = set()

        if self.sprint_vazio():
            print(" ⚠️Nenhuma sprint ativa encontrada. Abortando fluxo")
            return

        cenarios = self.planilha.df_cenarios
        historias = self.planilha.df_descricao

        tcs_existentes = self.obter_tcs_existentes()

        while True:

            sts_elements = self.wait.until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, "div.task-number a")
                )
            )

            sts_numeros = [el.text.strip().upper() for el in sts_elements]

            for sts in sts_numeros:

                df_sts = historias[historias["Card no ServiceNow"] == sts]

                if df_sts.empty:
                    continue

                try:

                    linha = self.wait.until(
                        EC.presence_of_element_located(
                            (By.XPATH, f"//a[normalize-space()='{sts}']")
                        )
                    )

                    botao = linha.find_element(
                        By.XPATH,
                        "./ancestor::div[contains(@class,'task-number')]"
                        "/following::a[contains(.,'Adicionar')][1]",
                    )

                except Exception as e:

                    print(f" ❌Erro ao localizar {sts}: {e}")
                    continue

                self.driver.execute_script(
                    "arguments[0].scrollIntoView({block:'center'});", botao
                )

                time.sleep(1)

                cenarios_criados_por_sts.add(sts)

                print(f"\n    ➡️{sts}")

                for _, row in df_sts.iterrows():

                    id_caso = int(row["ID"])

                    if id_caso in tcs_existentes:

                        print(f"     ℹ️TC{id_caso} já consta no ServiceNow\n")

                        continue

                    funcionalidade = row["Funcionalidade"]
                    caso_teste = row["Caso de teste"]

                    titulo = f"TC{id_caso}_{funcionalidade}_{caso_teste}"

                    print(f"     📢Criando cenário: {titulo}")

                    df_cenario = cenarios[cenarios["ID"].astype(int) == id_caso].copy()

                    self.processar_cenario(botao, titulo, df_cenario)

                    tcs_existentes.add(id_caso)

            # terminou a página atual
            if not self.proxima_pagina_servicenow():
                break

        if self.executar_no_servicenow == "Executar":

            print(" 📢Executando os cenários...")

            self.fechar_todos_modais()

            resultados = tratar_words(self.caminho)

            for sts in cenarios_criados_por_sts:

                df_sts = historias[historias["Card no ServiceNow"] == sts]

                tcs = df_sts["ID"].astype(int).tolist()

                executar_cenarios(self.driver, sts, tcs, resultados)

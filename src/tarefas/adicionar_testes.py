from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import pandas as pd
from selenium.webdriver.common.keys import Keys

from src.tarefas.checkbox import selecionar_checkbox


class Cenarios_Testes:
    def __init__(self, servicenow, aba):
        self.servicenow = servicenow
        self.planilha = servicenow.planilha
        self.aba = aba
        self.wait = WebDriverWait(self.servicenow.driver, 10)
        self.driver = self.servicenow.driver

    def obter_tcs_existentes(self):

        self.driver.switch_to.default_content()

        # 🔥 espera STS (isso garante que SPA terminou render)
        self.wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.task-number a"))
        )

        time.sleep(2)  # necessário no ServiceNow (render async)

        elementos = self.driver.find_elements(By.XPATH, "//span[contains(.,'TC')]")

        ids_existentes = set()

        for el in elementos:
            texto = el.text.strip().upper()

            if not texto.startswith("TC"):
                continue

            try:
                numero = int(texto.split("_")[0].replace("TC", "").strip())
                ids_existentes.add(numero)
            except:
                pass

        return ids_existentes

    def sprint_vazio(self):

        self.driver.switch_to.default_content()

        try:
            self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.task-number"))
            )
            return False

        except:
            # se não tem STS, checa mensagem explícita
            vazio = self.driver.find_elements(
                By.XPATH, "//h1[contains(., 'Não há nenhum sprint atual')]"
            )
            return len(vazio) > 0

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

        raise Exception("iframe não encontrado")

    # ================================
    # ADICIONAR STEP
    # ================================
    def clicar_adicionar_etapa(self):
        self.entrar_iframe_modal()

        add_step = self.wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "div.add_step a[aria-label='Add step']")
            )
        )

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

        # 🔥 ESPERA CRÍTICA (resolve seu bug)
        self.wait.until(lambda d: campo.get_attribute("value") == texto)

        # print(f"     ➡️ {texto}")

        # 🔥 agora sim pode dar ENTER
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

        # 🔥 sair do iframe (OBRIGATÓRIO)
        self.driver.switch_to.default_content()

        botao = self.wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[.//span[contains(text(),'Fechar o Formulário')]]")
            )
        )

        self.driver.execute_script("arguments[0].click();", botao)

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

        self.wait.until(EC.staleness_of(criar))

        self.clicar_adicionar_etapa()

        # 🔥 cria passos
        self.adicionar_steps_por_id(df_cenario)

        # 🔥 AGORA marca os checkboxes
        selecionar_checkbox(self.driver)

        time.sleep(1)

        print("   ✅Cenario criado")

        self.fechar_modal()

        self.driver.switch_to.default_content()

    # ================================
    # MAIN
    # ================================
    def criar_cenarios(self):
        # Valida sprint vazio
        if self.sprint_vazio():
            print("⚠️Nenhuma sprint ativa encontrada. Abortando fluxo.")
            return

        cenarios = self.planilha.df_cenarios
        historias = self.planilha.df_descricao

        sts_elements = self.wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.task-number a"))
        )

        botoes = self.wait.until(
            EC.presence_of_all_elements_located(
                (By.XPATH, "//a[contains(., 'Adicionar')]")
            )
        )

        print("\n⚫Cenários de testes")

        # 🔥 pega TCs já existentes
        tcs_existentes = self.obter_tcs_existentes()

        for i, elemento in enumerate(sts_elements):

            sts = elemento.text.strip().upper()
            df_sts = historias[historias["Card no ServiceNow"] == sts]

            if df_sts.empty:
                continue

            print(f"\n ➡️{sts}")

            botao = botoes[i]

            for _, row in df_sts.iterrows():

                id_caso = int(row["ID"])
                funcionalidade = row["Funcionalidade"]
                caso_tese = row["Caso de teste"]

                titulo = f"TC {id_caso}_{funcionalidade}_{caso_tese}"

                # 🔥 valida só pelo ID
                if id_caso in tcs_existentes:
                    print(f"   📢TC {id_caso} já consta no ServiceNow")
                    continue

                print(f"   ⏳Criando cenário: {titulo}")

                df_cenario = cenarios[cenarios["ID"].astype(int) == id_caso].copy()

                self.processar_cenario(botao, titulo, df_cenario)

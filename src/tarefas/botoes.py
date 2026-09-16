from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
import time

from src.uteis.wait import wait_10, wait_30


def clicar_botao_pronto(driver):

    wait = WebDriverWait(driver, 10)

    try:

        botao_pronto = wait.until(
            EC.presence_of_all_elements_located((By.ID, "sysverb_mark_as_ready"))
        )

        for botao in botao_pronto:

            if botao.is_displayed() and botao.is_enabled():

                driver.execute_script("arguments[0].click();", botao)

                print("     ✅Botão 'Pronto' clicado com sucesso")

                return

        print("   ❌Nenhum botão 'Pronto' disponível")

    except TimeoutException:

        print("   ❌Botão 'Pronto' não encontrado")


def clicar_botao_executar_da_STS(driver, sts):

    wait = WebDriverWait(driver, 10)

    try:

        link_sts = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, f"//a[normalize-space()='{sts}']")
            )
        )

        container = link_sts.find_element(
            By.XPATH, "./ancestor::div[contains(@class,'panel-right-wrapper')]"
        )

        botao_executar = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    f"""
                    //a[normalize-space()='{sts}']
                    /ancestor::div[contains(@class,'panel-right-wrapper')]
                    //button[contains(@class,'btn-run-ready-tests')]
                    """,
                )
            )
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});", botao_executar
        )

        wait.until(
            lambda d: botao_executar.is_displayed() and botao_executar.is_enabled()
        )

        driver.execute_script("arguments[0].click();", botao_executar)

        print(f"    ✅Botão 'Executar' da {sts} clicado com sucesso")

    except Exception as e:

        print(f"    ❌Erro ao clicar no botão Executar da {sts}: {e}")


def clicar_botao_executar_pup_up(driver):

    wait = WebDriverWait(driver, 10)

    try:
        # espera a nova janela abrir
        wait.until(EC.number_of_windows_to_be(2))
        # muda para a nova janela
        driver.switch_to.window(driver.window_handles[-1])

        botao_executar = wait.until(
            EC.element_to_be_clickable(
                (
                    By.ID,
                    "ok_button",
                )
            )
        )

        botao_executar.click()

        print("    ✅Botão 'Executar' do pop-up clicado com sucesso")

    except TimeoutException:

        print("    ❌Botão 'Executar' pop-up não encontrado")


def clicar_na_lupa(driver):

    wait = WebDriverWait(driver, 10)

    return wait.until(EC.element_to_be_clickable((By.ID, "lookup.template_id")))


def clicar_aprovar(driver, passo):

    botao = passo.find_elements(
        By.XPATH, ".//i[contains(@aria-label,'Marcar como aprovado')]"
    )

    wait_10(driver).until(
        EC.visibility_of_any_elements_located(
            (
                By.XPATH,
                "//div[contains(@class, 'step-desc ng-binding')]",
            )
        )
    )

    if botao:
        botao[0].click()


def clicar_reprovar(driver, passo):

    botao = passo.find_elements(
        By.XPATH, ".//i[contains(@aria-label,'Marcar como falha')]"
    )

    wait_10(driver).until(
        EC.visibility_of_any_elements_located(
            (
                By.XPATH,
                "//div[contains(@class, 'step-desc ng-binding')]",
            )
        )
    )

    if botao:
        botao[0].click()

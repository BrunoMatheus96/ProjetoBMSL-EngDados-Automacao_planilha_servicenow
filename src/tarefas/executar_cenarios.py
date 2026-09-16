import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from src.tarefas.botoes import (
    clicar_aprovar,
    clicar_botao_executar_da_STS,
    clicar_botao_executar_pup_up,
    clicar_na_lupa,
    clicar_reprovar,
)
from src.uteis.data import data_hoje
from selenium.common.exceptions import TimeoutException

from src.uteis.wait import wait_10
from src.tarefas.perguntar_processos import perguntar_apos_erro_no_step
from src.uteis.tratativas import padronizar_texto


def executar_cenarios(driver, sts, tcs, resultados):

    resultado = validar_resultados(driver, sts, tcs)

    if resultado == "nenhum_validado":

        print("\n  📢Iniciando execução da STS completa...")
        clicar_botao_executar_da_STS(driver, sts)
        preencher_campos(driver, sts)
        clicar_botao_executar_pup_up(driver)
        marcar_status(driver, resultados)

    elif isinstance(resultado, tuple):

        status, cenarios_pendentes = resultado

        if status == "parcialmente_validado":

            print("  📢Executando apenas cenários pendentes...")

            for cenario in cenarios_pendentes:

                print(f"      ➡️{cenario['numero']} - " f"{cenario['descricao']}")

                # abrir_cenario(driver, cenario["numero"])
                # clicar_executar_cenario(driver)

    elif resultado == "todos_validados":

        print("  ✅Nada para executar")


def validar_resultados(driver, sts, tcs):

    print(f"\n  📢Verificando cenários da {sts}...")

    linhas = driver.find_elements(By.CSS_SELECTOR, "tr[role='row']")

    cenarios = []

    for linha in linhas:

        descricao = linha.find_elements(
            By.CSS_SELECTOR, "td[data-th='Descrição resumida'] span"
        )

        if not descricao:
            continue

        descricao = descricao[0].text

        # Verifica se pertence a algum TC da STS
        if not any(f"TC {tc}_" in descricao for tc in tcs):
            continue

        numero = linha.find_element(By.XPATH, ".//a[contains(., 'TEMT')]").text

        resultado = linha.find_elements(
            By.CSS_SELECTOR, "td.test-result a.test-result-text"
        )

        validado = bool(resultado)

        status = resultado[0].text if resultado else "Cenário não executado"

        cenarios.append(
            {
                "numero": numero,
                "descricao": descricao,
                "validado": validado,
                "status": status,
            }
        )

    total = len(cenarios)
    validados = sum(1 for c in cenarios if c["validado"])

    # REGRA 1
    if total > 0 and validados == total:

        print("   ✅Sem cenários pendentes")

        return "todos_validados"

    # REGRA 2
    elif validados == 0:

        print("   ℹ️Nenhum cenário validado")

        return "nenhum_validado"

    # REGRA 3
    else:

        print("     ℹ️Há cenários " "validados e não validados")

        for cenario in cenarios:

            situacao = "VALIDADO" if cenario["validado"] else "PENDENTE"

            print(
                f"      ➡️{cenario['numero']} - "
                f"{cenario['descricao']} -> "
                f"{situacao}"
            )

        cenarios_pendentes = [c for c in cenarios if not c["validado"]]

        return "parcialmente_validado", cenarios_pendentes


def preencher_campos(driver, sts):

    # espera a nova janela abrir
    wait_10(driver).until(EC.number_of_windows_to_be(2))
    driver.switch_to.window(driver.window_handles[-1])

    # Preencher o 'Nome de Execução'
    campo_nome_execucao = wait_10(driver).until(
        EC.visibility_of_element_located((By.ID, "run_name"))
    )
    campo_nome_execucao.clear()
    campo_nome_execucao.send_keys(f"EXEC-{sts}-{data_hoje()}")
    print("    ✅Campo 'Nome de Execução' preenchido com sucesso")

    # Preencher o Ambiente de execução
    clicar_na_lupa(driver).click()
    # espera a nova janela abrir
    wait_10(driver).until(EC.number_of_windows_to_be(3))
    # muda para a nova janela
    driver.switch_to.window(driver.window_handles[-1])
    ambiente = wait_10(driver).until(
        EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(text(), 'Ambiente de homologação')]")
        )
    )
    ambiente.click()
    print("    ✅Campo 'Ambiente de execução' preenchido com sucesso")


def marcar_status(driver, resultados):
    try:
        cenario_atual = (
            wait_10(driver)
            .until(
                EC.visibility_of_element_located(
                    (
                        By.XPATH,
                        "//span[contains(@class, 'test-description text-ellipsis')]",
                    )
                )
            )
            .text.strip()
        )

        time.sleep(1)

        for resultado in resultados:

            nome_doc = resultado["arquivo"]
            status = padronizar_texto(resultado["status"])

            if cenario_atual != nome_doc:
                print(f"{cenario_atual} é diferente de {nome_doc}")
                continue

            if status == "sucesso":
                clicar_aprovar(driver)
            elif status == "falha":
                marcar_passos(driver, resultado)

    except TimeoutException:
        print("    ❌Campos não marcados")


def marcar_passos(driver, resultado):

    passos_tela = wait_10(driver).until(
        EC.visibility_of_any_elements_located(
            (
                By.XPATH,
                "//div[contains(@class,'step-desc ng-binding')]",
            )
        )
    )

    passos_erro = sorted(
        int(p.strip()) for p in resultado["passos"].split(",") if p.strip()
    )

    for indice, passo in enumerate(passos_tela, start=1):

        if indice in passos_erro:

            clicar_reprovar(driver, passo)

            continuar = perguntar_apos_erro_no_step()

            if not continuar:
                return

        else:

            clicar_aprovar(driver, passo)

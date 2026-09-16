from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def selecionar_checkbox(driver):

    xpath = "//textarea[contains(@aria-label,'Resultado esperado')]/ancestor::li//input[@type='checkbox']"

    WebDriverWait(driver, 20).until(
        EC.presence_of_all_elements_located((By.XPATH, xpath))
    )

    checkboxes = driver.find_elements(By.XPATH, xpath)

    for cb in checkboxes:

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            cb
        )

        if not cb.is_selected():

            driver.execute_script("arguments[0].click();", cb)

            WebDriverWait(driver, 5).until(
                lambda d: cb.is_selected()
            )

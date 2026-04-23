from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait


def selecionar_checkbox(driver):
    wait = WebDriverWait(driver, 10)

    xpath = "//textarea[contains(@aria-label,'Resultado esperado')]/ancestor::li//input[@type='checkbox']"

    checkboxes = driver.find_elements(By.XPATH, xpath)

    for cb in checkboxes:
        if not cb.is_selected():
            driver.execute_script("arguments[0].click();", cb)

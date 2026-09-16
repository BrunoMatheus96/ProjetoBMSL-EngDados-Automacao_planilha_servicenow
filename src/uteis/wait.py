from selenium.webdriver.support.ui import WebDriverWait

def wait_10(driver, timeout = 10):
        return WebDriverWait(driver, timeout)

def wait_30(driver, timeout = 30):
        return WebDriverWait(driver, timeout)
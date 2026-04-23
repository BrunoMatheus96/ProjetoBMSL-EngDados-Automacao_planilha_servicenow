from selenium import webdriver
from selenium.webdriver.edge.options import Options


def acessar_edge():
    try:
        options = Options()

        options.add_argument("--remote-debugging-port=9222")

        options.add_argument(r"--user-data-dir=C:\temp\edge-profile")

        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")

        driver = webdriver.Edge(options=options)
        return driver

    except Exception as e:
        print("Erro em acessar_edge:", e)
        return None

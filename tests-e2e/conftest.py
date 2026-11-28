import os
import time
import tempfile
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = os.getenv("BASE_URL", "http://localhost:3333")
CARPETA_EVIDENCIA = "screenshots"

@pytest.fixture
def driver():
    descargas = tempfile.mkdtemp(prefix="descargas_")
    options = webdriver.ChromeOptions()
    if os.getenv("CI") == "true" or os.getenv("HEADLESS") == "1":
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_experimental_option("prefs", {
        "download.default_directory": descargas,
        "download.prompt_for_download": False,
    })
    d = webdriver.Chrome(options=options)
    d.descargas = descargas
    yield d
    d.quit()


def esperar_descarga(driver, prefijo="documento-", timeout=20):
    """Espera a que aparezca un archivo descargado y devuelve su ruta."""
    fin = time.time() + timeout
    while time.time() < fin:
        archivos = [
            f for f in os.listdir(driver.descargas)
            if f.startswith(prefijo) and not f.endswith(".crdownload")
        ]
        if archivos:
            return os.path.join(driver.descargas, archivos[0])
        time.sleep(0.5)
    raise AssertionError("El documento no se descargó a tiempo")


def tid(nombre):
    """Selector por data-testid."""
    return (By.CSS_SELECTOR, f'[data-testid="{nombre}"]')


def esperar(driver, localizador, timeout=15):
    return WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located(localizador)
    )


def esperar_texto(driver, texto, timeout=15):
    """Espera un texto visible en pantalla (por ejemplo, un toast de sonner)."""
    return esperar(driver, (By.XPATH, f"//*[contains(text(), '{texto}')]"), timeout)


def capturar(driver, nombre):
    """Guarda un pantallazo como evidencia para el informe."""
    os.makedirs(CARPETA_EVIDENCIA, exist_ok=True)
    driver.save_screenshot(f"{CARPETA_EVIDENCIA}/{nombre}.png")


def hacer_login(driver, usuario, password):
    driver.get(f"{BASE_URL}/login")
    esperar(driver, tid("input-nombre-usuario")).send_keys(usuario)
    driver.find_element(*tid("input-password")).send_keys(password)
    driver.find_element(*tid("button-login")).click()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        d = item.funcargs.get("driver")
        if d:
            capturar(d, f"FALLO_{item.name}")
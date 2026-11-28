from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from conftest import hacer_login, esperar_texto, capturar


def test_login_exitoso(driver):
    """RF-1.1: un usuario válido inicia sesión y llega al home."""
    hacer_login(driver, "admin", "admin")
    esperar_texto(driver, "Sesión iniciada")
    WebDriverWait(driver, 15).until(EC.url_contains("/home"))
    capturar(driver, "login_exitoso")
    assert "/home" in driver.current_url


def test_login_fallido(driver):
    """RF-1.1: credenciales inválidas muestran error y no dejan entrar."""
    hacer_login(driver, "admin", "clave-incorrecta")
    esperar_texto(driver, "Credenciales inválidas")
    capturar(driver, "login_fallido")
    assert "/login" in driver.current_url
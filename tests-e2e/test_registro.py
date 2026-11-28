import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, tid, esperar, esperar_texto, hacer_login, capturar


def test_registro_paciente_y_acceso(driver):
    """RF-2.1: un visitante se registra como paciente y luego puede ingresar."""
    sufijo = int(time.time())
    usuario = f"qa_{sufijo}"
    password = "Prueba-12345!"  # cumple tanto el frontend (6) como la política del ERS (12)

    driver.get(f"{BASE_URL}/registro")
    esperar(driver, tid("input-registro-nombre-usuario")).send_keys(usuario)
    driver.find_element(*tid("input-registro-correo")).send_keys(f"{usuario}@cuidarte.test")
    driver.find_element(*tid("input-registro-password")).send_keys(password)
    driver.find_element(*tid("button-registro-crear-cuenta")).click()

    esperar_texto(driver, "Cuenta creada exitosamente")
    WebDriverWait(driver, 15).until(EC.url_contains("/login"))
    capturar(driver, "registro_exitoso")

    hacer_login(driver, usuario, password)
    WebDriverWait(driver, 15).until(EC.url_contains("/home"))
    capturar(driver, "registro_login_nuevo_usuario")
    assert "/home" in driver.current_url
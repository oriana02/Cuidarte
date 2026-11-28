import os
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from conftest import (BASE_URL, hacer_login, esperar, capturar,
                      esperar_descarga)
from helpers_api import (registrar_paciente, login_api,
                         paciente_id_desde_token, crear_examen_con_documento)


def test_paciente_ve_y_descarga_su_examen(driver):
    """RF-4.1 y RF-4.2: el paciente ve su examen y descarga el documento."""
    usuario = f"pac_{int(time.time())}"
    password = "Prueba-12345!"

    # Preparación por API
    registrar_paciente(usuario, password)
    paciente_id = paciente_id_desde_token(login_api(usuario, password))
    nombre_archivo = crear_examen_con_documento(paciente_id)

    # Prueba por interfaz
    hacer_login(driver, usuario, password)
    WebDriverWait(driver, 15).until(EC.url_contains("/home"))
    driver.get(f"{BASE_URL}/mis-resultados")

    # Cada examen es un acordeón: se expande haciendo clic en su cabecera
    esperar(driver, (By.XPATH, "//*[contains(text(), 'Completado')]"), 40).click()
    boton_doc = esperar(
        driver, (By.XPATH, f"//button[contains(., '{nombre_archivo}')]"), 40
    )
    capturar(driver, "paciente_ve_su_examen")

    boton_doc.click()
    ruta = esperar_descarga(driver)
    capturar(driver, "paciente_descarga_documento")
    assert os.path.getsize(ruta) > 0
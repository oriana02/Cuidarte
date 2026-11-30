import os
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
    StaleElementReferenceException,
)
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from conftest import BASE_URL, esperar, esperar_texto, hacer_login, capturar

PDF_PRUEBA = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "performance", "files", "examen.pdf")
)


def abrir_formulario_examen(driver):
    driver.get(f"{BASE_URL}/examenes")
    xp_tab = "//button[@role='tab'][contains(., 'Nuevo Examen')]"

    # 1) Esperar a que la vista termine de cargar (sin spinner y con la tabla visible)
    WebDriverWait(driver, 40).until(EC.invisibility_of_element_located(
        (By.XPATH, "//*[contains(text(), 'Cargando información')]")))
    esperar(driver, (By.XPATH,
        "//*[contains(text(), 'No hay registros') or contains(text(), 'Tipo de Examen')]"))

    # 2) Click por JS + verificar que la pestaña cambió y que el formulario existe
    for _ in range(4):
        tab = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, xp_tab)))
        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'}); arguments[0].click();", tab)
        try:
            WebDriverWait(driver, 8).until(lambda d: d.find_element(
                By.XPATH, xp_tab).get_attribute("aria-selected") == "true")
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.NAME, "diagnosis")))
            return
        except TimeoutException:
            time.sleep(2)

    # 3) Diagnóstico claro si falla
    estado = driver.find_element(By.XPATH, xp_tab).get_attribute("aria-selected")
    capturar(driver, "FALLO_abrir_formulario_examen")
    raise AssertionError(
        f"No se pudo abrir 'Nuevo Examen': aria-selected={estado}, "
        f"campo diagnosis presente={bool(driver.find_elements(By.NAME, 'diagnosis'))}")


def elegir_opcion_mui(driver, etiqueta, intentos=4):
    """Abre un Select de Material UI por su etiqueta, elige la primera opción y
    confirma que el valor quedó seleccionado."""
    xp_combo = f"//label[contains(., '{etiqueta}')]/following-sibling::div//div[@role='combobox']"
    listbox = (By.CSS_SELECTOR, "ul[role='listbox']")
    for _ in range(intentos):
        WebDriverWait(driver, 10).until(EC.invisibility_of_element_located(listbox))
        combo = WebDriverWait(driver, 40).until(EC.element_to_be_clickable((By.XPATH, xp_combo)))
        ActionChains(driver).move_to_element(combo).click().perform()
        try:
            WebDriverWait(driver, 8).until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "ul[role='listbox'] li[role='option']")))
            time.sleep(0.5)
            opcion = driver.find_element(By.CSS_SELECTOR, "ul[role='listbox'] li[role='option']")
            driver.execute_script("arguments[0].click();", opcion)
            WebDriverWait(driver, 10).until(EC.invisibility_of_element_located(listbox))
            WebDriverWait(driver, 5).until(lambda d: d.find_element(By.XPATH, xp_combo)
                .text.replace("\u200b", "").strip() != "")
            return
        except (TimeoutException, ElementClickInterceptedException, StaleElementReferenceException):
            ActionChains(driver).send_keys(Keys.ESCAPE).perform()
            time.sleep(3)
    capturar(driver, f"FALLO_opciones_{etiqueta.replace(' ', '_')}")
    raise AssertionError(f"El select '{etiqueta}' no quedó seleccionado tras {intentos} intentos")


@pytest.mark.xfail(
    reason="DEF-03: en CI el select 'Tipo de Examen' no queda seleccionado (BD/entorno de CI); pasa en local",
    strict=False,
)
def test_medico_crea_examen_con_documento(driver):
    hacer_login(driver, "medico", "medico")
    WebDriverWait(driver, 15).until(EC.url_contains("/home"))

    abrir_formulario_examen(driver)
    elegir_opcion_mui(driver, "Tipo de Examen")
    elegir_opcion_mui(driver, "Paciente")  # el paciente debe elegirse ANTES de adjuntar

    driver.find_element(By.NAME, "diagnosis").send_keys("Diagnóstico automatizado E2E")
    driver.find_element(By.NAME, "tratamiento").send_keys("N/A")

    # El input del dropzone está oculto, pero Selenium puede enviarle la ruta
    driver.find_element(By.CSS_SELECTOR, "input[type='file']").send_keys(PDF_PRUEBA)
    esperar_texto(driver, "Archivo listo para subir")

    driver.find_element(
        By.XPATH, "//button[@type='submit' and contains(., 'Crear Examen')]"
    ).click()

    esperar_texto(driver, "Examen creado exitosamente", timeout=20)
    esperar_texto(driver, "Documento subido exitosamente", timeout=20)
    capturar(driver, "medico_crea_examen_con_documento")
import os
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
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

def elegir_opcion_mui(driver, etiqueta):
    """Abre un Select de Material UI por su etiqueta y elige la primera opción."""
    combo = WebDriverWait(driver, 40).until(EC.element_to_be_clickable((
        By.XPATH,
        f"//label[contains(., '{etiqueta}')]/following-sibling::div//div[@role='combobox']",
    )))
    combo.click()
    esperar(driver, (By.CSS_SELECTOR, "li[role='option']")).click()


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
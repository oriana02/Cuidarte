import os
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
    # El click a veces no surtió efecto en CI: verificar y reintentar
    for _ in range(3):
        tab = WebDriverWait(driver, 40).until(EC.element_to_be_clickable(
            (By.XPATH, "//button[@role='tab'][contains(., 'Nuevo Examen')]")
        ))
        tab.click()
        try:
            WebDriverWait(driver, 6).until(EC.visibility_of_element_located(
                (By.XPATH, "//*[contains(text(), 'Registrar nuevo examen')]")
            ))
            return
        except TimeoutException:
            continue
    raise AssertionError("No se pudo abrir la pestaña 'Nuevo Examen' tras 3 intentos")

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
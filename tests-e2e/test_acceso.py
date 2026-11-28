import time
import pytest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from conftest import BASE_URL, hacer_login, esperar_texto, capturar


@pytest.mark.parametrize("ruta", ["/usuarios", "/auditoria"])
def test_paciente_no_accede_a_vistas_de_admin(driver, ruta):
    """RB-1 y NFR-SEG-4: un paciente no puede usar vistas de administración."""
    hacer_login(driver, "paciente", "paciente")
    WebDriverWait(driver, 15).until(EC.url_contains("/home"))
    driver.get(f"{BASE_URL}{ruta}")
    esperar_texto(driver, "No autorizado")
    capturar(driver, f"paciente_bloqueado{ruta.replace('/', '_')}")


def test_admin_si_accede_a_usuarios(driver):
    """Control positivo: el admin entra y no ve el mensaje de bloqueo."""
    hacer_login(driver, "admin", "admin")
    WebDriverWait(driver, 15).until(EC.url_contains("/home"))
    driver.get(f"{BASE_URL}/usuarios")
    time.sleep(3)
    capturar(driver, "admin_accede_usuarios")
    assert "No autorizado" not in driver.find_element(By.TAG_NAME, "body").text


@pytest.mark.xfail(
    reason="Posible defecto: /pacientes/nuevo solo exige autenticación en el router "
           "(RequireMedico existe pero no se usa)",
    strict=False,
)
def test_paciente_no_abre_formulario_de_pacientes(driver):
    """Defensa en profundidad en el frontend (NFR-SEG-4)."""
    hacer_login(driver, "paciente", "paciente")
    WebDriverWait(driver, 15).until(EC.url_contains("/home"))
    driver.get(f"{BASE_URL}/pacientes/nuevo")
    esperar_texto(driver, "No autorizado", timeout=8)
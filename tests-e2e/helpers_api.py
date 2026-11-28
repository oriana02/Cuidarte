import base64
import json
import os
import random
import requests

API_URL = os.getenv("API_URL", "http://localhost:4444")
PDF_PRUEBA = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "performance", "files", "examen.pdf")
)


def rut_valido():
    cuerpo = random.randint(10_000_000, 25_000_000)
    suma, mult = 0, 2
    for d in reversed(str(cuerpo)):
        suma += int(d) * mult
        mult = 2 if mult == 7 else mult + 1
    resto = 11 - suma % 11
    dv = "0" if resto == 11 else "K" if resto == 10 else str(resto)
    return f"{cuerpo}-{dv}"


def login_api(usuario, password):
    r = requests.post(f"{API_URL}/autenticacion/login",
                      json={"nombre_usuario": usuario, "password": password})
    r.raise_for_status()
    return r.json()["token"]


def paciente_id_desde_token(token):
    payload = token.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    return int(json.loads(base64.urlsafe_b64decode(payload))["pacienteId"])


def registrar_paciente(usuario, password):
    r = requests.post(f"{API_URL}/autenticacion/registro", json={
        "nombre_usuario": usuario,
        "password": password,
        "correo": f"{usuario}@cuidarte.test",
        "rut": rut_valido(),
    })
    r.raise_for_status()


def crear_examen_con_documento(paciente_id):
    """Un médico crea un examen y le adjunta el PDF. Devuelve el nombre del archivo."""
    token = login_api("medico", "medico")
    h = {"Authorization": f"Bearer {token}"}
    tipo_id = requests.get(f"{API_URL}/tipo-examen").json()[0]["id"]

    examen = requests.post(f"{API_URL}/examenes", headers=h, json={
        "tipo_examen_medico_id": tipo_id,
        "paciente_id": paciente_id,
        "diagnosis": "Examen preparado por prueba E2E",
        "tratamiento": "N/A",
    })
    examen.raise_for_status()

    with open(PDF_PRUEBA, "rb") as f:
        doc = requests.post(f"{API_URL}/documentos", headers=h,
                            data={"examen_medico_id": examen.json()["id"],
                                  "paciente_id": paciente_id},
                            files={"documento": ("examen.pdf", f, "application/pdf")})
    doc.raise_for_status()
    return "examen.pdf"
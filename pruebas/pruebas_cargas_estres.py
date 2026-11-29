import time
import unittest
from concurrent.futures import ThreadPoolExecutor, as_completed
from data.conexion import obtener_conexion, ErrorConexion
from data.expedientes import crear_expediente, listar_expedientes

TOTAL_PETICIONES = 500
HILOS_CONCURRENTES = 15
MARCA_PRUEBA = "PRUEBA_CARGA_HU18"


def obtener_datos_base():
    """Obtiene un IdPersona, Tramite, Area y Usuario válidos de la BD para la prueba."""
    con = obtener_conexion()
    try:
        cur = con.cursor()
        cur.execute("SELECT TOP 1 IdPersona FROM dbo.Persona")
        id_persona = cur.fetchone()[0]
        cur.execute("SELECT TOP 1 Nombre FROM dbo.Tramite")
        tramite = cur.fetchone()[0]
        cur.execute("SELECT TOP 1 Nombre FROM dbo.Area")
        area = cur.fetchone()[0]
        cur.execute("SELECT TOP 1 NombreUsuario FROM dbo.Usuario WHERE NombreUsuario = 'mesa01'")
        usuario = cur.fetchone()[0]
        return id_persona, tramite, area, usuario
    finally:
        con.close()


def limpiar_datos_prueba():
    """Elimina únicamente los expedientes creados durante esta prueba de estrés."""
    con = obtener_conexion()
    try:
        cur = con.cursor()
        cur.execute("DELETE FROM dbo.Expediente WHERE Asunto LIKE ?", (f"{MARCA_PRUEBA}%",))
        con.commit()
    finally:
        con.close()


def ejecutar_peticion_estres(indice, datos_base):
    """Alterna inserción real de expediente (20%) y consulta con JOINs (80%)."""
    inicio = time.perf_counter()
    id_persona, tramite, area, usuario = datos_base
    try:
        if indice % 5 == 0:
            crear_expediente({
                "id_persona": id_persona,
                "tramite": tramite,
                "subtipo": None,
                "area": area,
                "canal": "VIRTUAL",
                "asunto": f"{MARCA_PRUEBA} - Solicitud #{indice}",
                "folios": 2,
                "adjunto": None,
                "registrado_por": usuario,
            })
        else:
            _ = listar_expedientes()

        duracion = time.perf_counter() - inicio
        return True, duracion, None
    except (ErrorConexion, Exception) as e:
        duracion = time.perf_counter() - inicio
        return False, duracion, str(e)


class TestCargaYEstres(unittest.TestCase):
    def test_carga_y_estres_completo(self):
        datos_base = obtener_datos_base()
        print(f"\n[HU-18] Iniciando prueba mixta (escritura + lectura): {TOTAL_PETICIONES} peticiones con {HILOS_CONCURRENTES} hilos...")
        inicio_global = time.perf_counter()

        exitosos = 0
        fallidos = 0
        tiempos = []
        errores = []

        try:
            with ThreadPoolExecutor(max_workers=HILOS_CONCURRENTES) as executor:
                futuros = [
                    executor.submit(ejecutar_peticion_estres, i, datos_base)
                    for i in range(TOTAL_PETICIONES)
                ]
                for futuro in as_completed(futuros):
                    ok, duracion, err = futuro.result()
                    tiempos.append(duracion)
                    if ok:
                        exitosos += 1
                    else:
                        fallidos += 1
                        errores.append(err)
        finally:
            limpiar_datos_prueba()

        tiempo_total = time.perf_counter() - inicio_global
        promedio_ms = (sum(tiempos) / len(tiempos)) * 1000 if tiempos else 0
        maximo_ms = max(tiempos) * 1000 if tiempos else 0
        throughput = TOTAL_PETICIONES / tiempo_total if tiempo_total > 0 else 0

        print("-" * 55)
        print(f"Tiempo total          : {tiempo_total:.2f} s")
        print(f"Peticiones exitosas   : {exitosos}/{TOTAL_PETICIONES}")
        print(f"Peticiones fallidas   : {fallidos}")
        print(f"Latencia promedio     : {promedio_ms:.2f} ms")
        print(f"Latencia máxima (pico): {maximo_ms:.2f} ms")
        print(f"Rendimiento           : {throughput:.2f} req/s")
        print("-" * 55)

        if errores:
            print(f"Ejemplo de error: {errores[0]}")

        self.assertEqual(fallidos, 0, "Hubo peticiones fallidas durante el estrés.")
        self.assertLess(promedio_ms, 2000, "La latencia promedio superó los 2 segundos.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
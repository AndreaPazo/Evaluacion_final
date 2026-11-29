
import time
import unittest
from concurrent.futures import ThreadPoolExecutor, as_completed
from data.conexion import obtener_conexion, ErrorConexion

TOTAL_PETICIONES = 500
HILOS_CONCURRENTES = 15


def ejecutar_consulta_concurrente(indice):
    """Abre una conexión, consulta expedientes y mide el tiempo de respuesta."""
    inicio = time.perf_counter()
    conn = None
    try:
        conn = obtener_conexion()  # Usa MesaPartes por defecto
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM expedientes")
        _ = cursor.fetchone()
        duracion = time.perf_counter() - inicio
        return True, duracion, None
    except (ErrorConexion, Exception) as e:
        duracion = time.perf_counter() - inicio
        return False, duracion, str(e)
    finally:
        if conn:
            conn.close()


class TestCargaYEstres(unittest.TestCase):
    def test_carga_concurrente_sql_server(self):
        print(f"\n[HU-18] Iniciando prueba: {TOTAL_PETICIONES} peticiones con {HILOS_CONCURRENTES} hilos...")
        inicio_global = time.perf_counter()

        exitosos = 0
        fallidos = 0
        tiempos = []
        errores = []

        with ThreadPoolExecutor(max_workers=HILOS_CONCURRENTES) as executor:
            futuros = [
                executor.submit(ejecutar_consulta_concurrente, i)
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

        tiempo_total = time.perf_counter() - inicio_global
        promedio_ms = (sum(tiempos) / len(tiempos)) * 1000 if tiempos else 0
        maximo_ms = max(tiempos) * 1000 if tiempos else 0
        throughput = TOTAL_PETICIONES / tiempo_total if tiempo_total > 0 else 0

        print("-" * 50)
        print(f"Tiempo total          : {tiempo_total:.2f} s")
        print(f"Peticiones exitosas   : {exitosos}/{TOTAL_PETICIONES}")
        print(f"Peticiones fallidas   : {fallidos}")
        print(f"Latencia promedio     : {promedio_ms:.2f} ms")
        print(f"Latencia máxima (pico): {maximo_ms:.2f} ms")
        print(f"Rendimiento           : {throughput:.2f} req/s")
        print("-" * 50)

        if errores:
            print(f"Ejemplo de error: {errores[0]}")

        # Criterios de aceptación (P.O.)
        self.assertEqual(fallidos, 0, "Hubo peticiones fallidas durante el estrés.")
        self.assertLess(promedio_ms, 2000, "La latencia promedio superó los 2 segundos.")


if __name__ == "__main__":
    unittest.main(verbosity=2)




Acta de Cierre - Sprint 4 -- 02.12.2026

1.Información General
Title Proyect: Sistema de Gestión Documentaria - Mesa de Partes Virtual MEF
Sprint: Sprint 4 (Cierre y Entrega Final)
Periodo: 26/11/2026 – 02/12/2026
Scrum Master: Wanda Roman

2.Resumen de Entregables Cerrados
- HU-18 (Pruebas de carga y estrés): Ejecución concurrente en `pruebas/pruebas_cargas_estres.py` con 500 peticiones en 15 hilos (20 % inserción real en `dbo.Expediente` y 80 % consulta con `JOIN`), obteniendo un tiempo total de 3.23 s, latencia promedio de 94.32 ms (meta < 2000 ms), pico máximo de 171.13 ms, rendimiento de 154.78 req/s y 0 errores.
- HU-19 (Estabilización UAT y carga): Verificación de flujos críticos sobre SQL Server sin regresiones funcionales.
- HU-20 (Integridad y datos limpios): Implementación de `SQL/limpiar_expedientes.sql` y `pruebas/verificar_integridad.py` para reiniciar registros de demostración manteniendo intactos los catálogos maestros y las cuentas semilla.
-HU-BIZ (Modelado de procesos en Bizagi):Diagrama BPMN del flujo de Mesa de Partes y derivación integrado al repositorio.

3. Retroalimentación
- Qué funcionó bien: Validación concurrente real contra SQL Server mediante hilos en Python, scripts reproducibles de limpieza para demostración y revisión cruzada por Pull Requests.
- Alcance controlado (Prototipo PSeInt): Archivo `pseint/mpv.psc` se mantuvo como prototipo algorítmico del Sprint 1 (flujo ciudadano, recepción inicial, búsqueda binaria y ordenamiento burbuja), trasladando la implementación completa de Funcionario y Administrador a la arquitectura modular en Python + SQL Server.

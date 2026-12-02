import sys
from data.conexion import transaccion, ErrorConexion

CONSULTAS = [
    ('Expedientes sin Persona', 'SELECT COUNT(*) FROM dbo.Expediente e LEFT JOIN dbo.Persona p ON e.IdPersona = p.IdPersona WHERE p.IdPersona IS NULL'),
    ('Expedientes sin Tramite', 'SELECT COUNT(*) FROM dbo.Expediente e LEFT JOIN dbo.Tramite t ON e.IdTramite = t.IdTramite WHERE t.IdTramite IS NULL'),
    ('Expedientes sin Area', 'SELECT COUNT(*) FROM dbo.Expediente e LEFT JOIN dbo.Area a ON e.IdArea = a.IdArea WHERE a.IdArea IS NULL'),
    ('Historial huerfano', 'SELECT COUNT(*) FROM dbo.HistorialExpediente h LEFT JOIN dbo.Expediente e ON h.IdExpediente = e.IdExpediente WHERE e.IdExpediente IS NULL'),
    ('Notificaciones huerfanas', 'SELECT COUNT(*) FROM dbo.Notificacion n LEFT JOIN dbo.Persona p ON n.IdPersona = p.IdPersona WHERE p.IdPersona IS NULL'),
    ('Codigos duplicados', 'SELECT COUNT(*) FROM (SELECT Codigo FROM dbo.Expediente GROUP BY Codigo HAVING COUNT(*) > 1) d'),
]

def ejecutar(limpiar=False):
    with transaccion() as cur:
        print('=== 1. VERIFICACION DE INTEGRIDAD ===')
        errores = 0
        for nombre, sql in CONSULTAS:
            cur.execute(sql)
            cant = cur.fetchone()[0]
            print(f'  - {nombre:<26}: {cant}')
            errores += cant
        if limpiar:
            print('=== 2. LIMPIEZA DE MOVIMIENTOS DEMO ===')
            cur.execute('DELETE FROM dbo.Notificacion')
            cur.execute('DELETE FROM dbo.HistorialExpediente')
            cur.execute('DELETE FROM dbo.Expediente')
            cur.execute("DBCC CHECKIDENT ('dbo.Notificacion', RESEED, 0)")
            cur.execute("DBCC CHECKIDENT ('dbo.HistorialExpediente', RESEED, 0)")
            cur.execute("DBCC CHECKIDENT ('dbo.Expediente', RESEED, 0)")
            print('  [OK] Tablas de movimiento limpiadas.')
        print('=== 3. CONTEO FINAL ===')
        for t in ['Area','Tramite','SubtipoTramite','Persona','Usuario','Expediente','HistorialExpediente','Notificacion']:
            cur.execute(f'SELECT COUNT(*) FROM dbo.{t}')
            print(f'  - dbo.{t:<22}: {cur.fetchone()[0]}')
        return errores == 0

if __name__ == '__main__':
    try:
        ejecutar(limpiar='--limpiar' in sys.argv)
    except ErrorConexion as e:
        print(f'[ERROR] {e}')

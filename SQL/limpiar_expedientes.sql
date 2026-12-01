USE MesaPartes;
GO

-- 1. Verificacion de integridad referencial
SELECT 'Expedientes sin persona' AS Validacion, COUNT(*) AS Cantidad FROM dbo.Expediente e LEFT JOIN dbo.Persona p ON e.IdPersona = p.IdPersona WHERE p.IdPersona IS NULL
UNION ALL
SELECT 'Historial huerfano', COUNT(*) FROM dbo.HistorialExpediente h LEFT JOIN dbo.Expediente e ON h.IdExpediente = e.IdExpediente WHERE e.IdExpediente IS NULL
UNION ALL
SELECT 'Notificaciones huerfanas', COUNT(*) FROM dbo.Notificacion n LEFT JOIN dbo.Persona p ON n.IdPersona = p.IdPersona WHERE p.IdPersona IS NULL
UNION ALL
SELECT 'Codigos duplicados', COUNT(*) FROM (SELECT Codigo FROM dbo.Expediente GROUP BY Codigo HAVING COUNT(*) > 1) d;
GO

-- 2. Limpieza controlada de movimientos de demo (orden por FK)
BEGIN TRANSACTION;
BEGIN TRY
    DELETE FROM dbo.Notificacion;
    DELETE FROM dbo.HistorialExpediente;
    DELETE FROM dbo.Expediente;
    DBCC CHECKIDENT ('dbo.Notificacion', RESEED, 0);
    DBCC CHECKIDENT ('dbo.HistorialExpediente', RESEED, 0);
    DBCC CHECKIDENT ('dbo.Expediente', RESEED, 0);
    COMMIT TRANSACTION;
    PRINT '[OK] Limpieza completada. Datos maestros intactos.';
END TRY
BEGIN CATCH
    ROLLBACK TRANSACTION;
    PRINT '[ERROR] ' + ERROR_MESSAGE();
END CATCH;
GO

-- 3. Resumen post-limpieza
SELECT 'Area' AS Tabla, COUNT(*) AS Registros FROM dbo.Area
UNION ALL SELECT 'Tramite', COUNT(*) FROM dbo.Tramite
UNION ALL SELECT 'Persona', COUNT(*) FROM dbo.Persona
UNION ALL SELECT 'Usuario', COUNT(*) FROM dbo.Usuario
UNION ALL SELECT 'Expediente', COUNT(*) FROM dbo.Expediente
UNION ALL SELECT 'HistorialExpediente', COUNT(*) FROM dbo.HistorialExpediente
UNION ALL SELECT 'Notificacion', COUNT(*) FROM dbo.Notificacion;
GO

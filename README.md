
Sistema de Inventario de Herramientas - Versión mejorada

Requisitos:
- Python 3.8+
- Flask (pip install flask)

Pasos:
1. Descomprime el zip y entra en la carpeta del proyecto.
2. Crea la base de datos de ejemplo (solo la primera vez):
   python init_db.py
3. Ejecuta la aplicación:
   python app.py
4. Abre en tu navegador:
   http://127.0.0.1:5000

Características añadidas:
- Crear/Editar/Eliminar empleados (no se permite eliminar si tiene préstamos pendientes).
- Crear/Editar/Eliminar herramientas (no se permite eliminar si aparece en el historial).
- Editar stock directamente al editar la herramienta.
- Registrar préstamos con múltiples herramientas (selección desde dropdown).
- Devoluciones parciales y completas (se actualiza stock automáticamente).
- Préstamos devueltos no aparecen en la lista de pendientes, pero sí en Historial.
- Comprobante imprimible con sección de firmas.

Notas:
- Si deseas permitir ingresar herramientas directamente desde el formulario de préstamo, puedo añadir una opción para crear herramientas "al vuelo".

import sqlite3

class DatabaseManager:
    def __init__(self, db_path):
        # El constructor ahora solo se encarga de la BD
        self.conexion = sqlite3.connect(db_path)
        self.cursor = self.conexion.cursor()
        self.crear_tabla()


    def crear_tabla(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS Tarea (
            id INTEGER PRIMARY KEY,
            descripcion TEXT NOT NULL,
            fecha_limite TEXT,
            prioridad TEXT,
            completada INTEGER DEFAULT 0
        )
        """)
        self.conexion.commit()


    def añadir_tarea(self, desc, fecha, prio):
        # Ahora recibe los datos como parámetros
        self.cursor.execute("INSERT INTO Tarea (descripcion, fecha_limite, prioridad) VALUES (?, ?, ?)",
                          (desc, fecha, prio))
        self.conexion.commit()


    def actualizar_lista(self):
        # Este método ahora DEVUELVE los datos, no actualiza la GUI
        self.cursor.execute("SELECT id, descripcion, completada, prioridad, fecha_limite FROM Tarea ORDER BY fecha_limite")
        tareas = self.cursor.fetchall()
        return tareas # Devuelve la lista de tuplas


    def modificar_tarea(self, desc, fecha, prio, id_tarea):
        self.cursor.execute("UPDATE Tarea SET descripcion = ?, fecha_limite = ?, prioridad = ? WHERE id = ?",
                            (desc, fecha, prio, id_tarea))
        self.conexion.commit()        


    def cargar_tarea_seleccionada(self, id_tarea):
        self.cursor.execute("SELECT descripcion, fecha_limite, prioridad FROM Tarea WHERE id = ?", (id_tarea,))
        tarea = self.cursor.fetchone()
        return tarea


    def eliminar_tarea(self, id_tarea):
        self.cursor.execute("DELETE FROM Tarea WHERE id = ?", (id_tarea,))
        self.conexion.commit()


    def marcar_completada(self, id_tarea):
        # Obtenemos el estado actual de la tarea
        self.cursor.execute("SELECT completada FROM Tarea WHERE id = ?", (id_tarea,))
        # fetchone() devuelve una tupla, ej: (0,) o (1,). Accedemos al primer elemento.
        estado_actual = self.cursor.fetchone()[0]
        
        # Calculamos el nuevo estado (si era 0 se convierte en 1, y si era 1 se convierte en 0)
        nuevo_estado = 1 if estado_actual == 0 else 0
        
        # Actualizamos la base de datos con el nuevo estado
        self.cursor.execute("UPDATE Tarea SET completada = ? WHERE id = ?", (nuevo_estado, id_tarea,))
        self.conexion.commit()


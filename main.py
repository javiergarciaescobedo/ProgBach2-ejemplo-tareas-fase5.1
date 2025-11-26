import tkinter as tk
from tkinter import messagebox
from database_manager import DatabaseManager

class App:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Gestor de Tareas")
        self.ventana.geometry("650x450")

        self.db = DatabaseManager('tareas.db')

        # --- Creación de Widgets ---
        # Frames para organizar
        frame_formulario = tk.Frame(self.ventana, pady=10)
        frame_botones = tk.Frame(self.ventana)
        frame_lista = tk.Frame(self.ventana, pady=10)

        # Posicionamiento de Frames
        frame_formulario.pack()
        frame_botones.pack()
        frame_lista.pack(fill=tk.BOTH, expand=True)

        # Widgets del Formulario
        tk.Label(frame_formulario, text="Descripción:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.campo_desc = tk.Entry(frame_formulario, width=40)
        self.campo_desc.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_formulario, text="Fecha Límite:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.campo_fecha = tk.Entry(frame_formulario)
        self.campo_fecha.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        tk.Label(frame_formulario, text="Prioridad:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.campo_prio = tk.Entry(frame_formulario)
        self.campo_prio.grid(row=1, column=3, padx=5, pady=5, sticky="ew")

        # Botones
        self.boton_add = tk.Button(frame_botones, text="Añadir Tarea", command=self.añadir_tarea)
        self.boton_add.pack(side=tk.LEFT, padx=10)

        self.boton_update = tk.Button(frame_botones, text="Modificar Tarea", command=self.modificar_tarea)
        self.boton_update.pack(side=tk.LEFT, padx=10)
        
        self.boton_delete = tk.Button(frame_botones, text="Eliminar Tarea", command=self.eliminar_tarea)
        self.boton_delete.pack(side=tk.LEFT, padx=10)

        self.boton_completar = tk.Button(frame_botones, text="Cambiar Estado", command=self.marcar_completada)
        self.boton_completar.pack(side=tk.LEFT, padx=10)

        # Lista
        tk.Label(frame_lista, text="Tareas Pendientes:").pack(anchor="w", padx=10)
        self.lista_tareas = tk.Listbox(frame_lista, width=80, height=15)
        self.lista_tareas.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
        self.lista_tareas.bind('<<ListboxSelect>>', self.cargar_tarea_seleccionada)

        self.actualizar_lista()


    def actualizar_lista(self):
        # Este es el nuevo método que actualiza la GUI
        self.lista_tareas.delete(0, tk.END)
        
        # 1. Pide los datos al gestor de la BD
        tareas = self.db.actualizar_lista() # Llama al método que devuelve las tareas
        
        # 2. Recorre los datos y los añade a la Listbox
        for tarea in tareas:
            id_t, desc_t, comp_t, prio_t, fecha_t = tarea
            estado = "[x]" if comp_t else "[ ]"
            texto = f"{id_t}: {estado} {desc_t} (Prio: {prio_t}) - Límite: {fecha_t}"
            self.lista_tareas.insert(tk.END, texto)


    def limpiar_campos(self):
        self.campo_desc.delete(0, tk.END)
        self.campo_fecha.delete(0, tk.END)
        self.campo_prio.delete(0, tk.END)
        self.lista_tareas.selection_clear(0, tk.END)


    def añadir_tarea(self):
        desc = self.campo_desc.get()
        fecha = self.campo_fecha.get()
        prio = self.campo_prio.get()
        if desc:
            self.db.añadir_tarea(desc, fecha, prio) # Llama al método de la otra clase

            self.limpiar_campos()
            self.actualizar_lista()
        else:
            messagebox.showwarning("Campo Vacío", "La descripción de la tarea no puede estar vacía.")
 

    def get_id_seleccionado(self):
        try:
            seleccionado = self.lista_tareas.get(self.lista_tareas.curselection())
            id_tarea = int(seleccionado.split(":")[0])
            return id_tarea
        except (tk.TclError, IndexError, ValueError):
            return None
        

    def cargar_tarea_seleccionada(self, event):
        # Primero, comprobamos si hay algo seleccionado para evitar errores
        if not self.lista_tareas.curselection():
            return
            
        id_tarea = self.get_id_seleccionado()
        if id_tarea:
            tarea = self.db.cargar_tarea_seleccionada(id_tarea)
            if tarea:
                desc, fecha, prio = tarea
                # Vaciamos los campos manualmente antes de insertar los nuevos datos
                self.campo_desc.delete(0, tk.END)
                self.campo_fecha.delete(0, tk.END)
                self.campo_prio.delete(0, tk.END)
                
                # Insertamos los datos de la tarea seleccionada
                self.campo_desc.insert(0, desc)
                self.campo_fecha.insert(0, fecha)
                self.campo_prio.insert(0, prio)


    def modificar_tarea(self):
        id_tarea = self.get_id_seleccionado()
        if id_tarea:
            desc = self.campo_desc.get()
            fecha = self.campo_fecha.get()
            prio = self.campo_prio.get()
            if desc:
                self.db.modificar_tarea(desc, fecha, prio, id_tarea) # Llama al método de la otra clase

                self.limpiar_campos()
                self.actualizar_lista()
            else:
                messagebox.showwarning("Campo Vacío", "La descripción no puede estar vacía.")
        else:
            messagebox.showinfo("Sin Selección", "Por favor, selecciona una tarea de la lista para modificar.")


    def eliminar_tarea(self):
        id_tarea = self.get_id_seleccionado()
        if id_tarea:
            if messagebox.askyesno("Confirmar Borrado", f"¿Estás seguro de que quieres eliminar la tarea {id_tarea}?"):
                self.db.eliminar_tarea(id_tarea) # Llama al método de la otra clase
                self.limpiar_campos()
                self.actualizar_lista()
        else:
            messagebox.showinfo("Sin Selección", "Por favor, selecciona una tarea de la lista para eliminar.")


    def marcar_completada(self):
        id_tarea = self.get_id_seleccionado()
        if id_tarea:
            self.db.marcar_completada(id_tarea)
            
            # Actualizamos la lista y limpiamos los campos para deseleccionar
            self.actualizar_lista()
            self.limpiar_campos()
        else:
            messagebox.showinfo("Sin Selección", "Por favor, selecciona una tarea para cambiar su estado.")


if __name__ == "__main__":
    ventana_principal = tk.Tk()
    app = App(ventana_principal)
    ventana_principal.mainloop()
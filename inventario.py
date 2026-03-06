import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
import hashlib


class Login:

    def __init__(self, root):
        self.root = root
        self.root.title("Iniciar Sesion")
        self.root.geometry("420x620")
        self.root.resizable(False, False)
        self.root.configure(bg="#1B3A5C")
        self.login_exitoso = False
        self.usuario_actual = None
        self.conectar_base_de_datos()
        self.construir_interfaz()
        self.centrar_ventana()

    def conectar_base_de_datos(self):
        try:
            ruta_db = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inventario.db")
            self.conexion = sqlite3.connect(ruta_db)
            self.cursor = self.conexion.cursor()
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    usuario   TEXT    NOT NULL UNIQUE,
                    password  TEXT    NOT NULL,
                    rol       TEXT    NOT NULL DEFAULT 'vendedor',
                    nombre    TEXT    NOT NULL
                )
            """)
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS productos (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre    TEXT    NOT NULL,
                    categoria TEXT    NOT NULL,
                    cantidad  INTEGER NOT NULL,
                    precio    REAL    NOT NULL
                )
            """)
            self.conexion.commit()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo conectar a la base de datos:\n{e}")
            self.root.destroy()

    def cifrar_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def construir_interfaz(self):
        frame_top = tk.Frame(self.root, bg="#1B3A5C", height=100)
        frame_top.pack(fill="x")
        frame_top.pack_propagate(False)

        tk.Label(frame_top, text="Gestion de Inventarios", font=("Segoe UI", 18, "bold"), bg="#1B3A5C", fg="white").pack(expand=True)

        frame_form = tk.Frame(self.root, bg="white", padx=40, pady=15)
        frame_form.pack(fill="both", expand=True)

        tk.Label(frame_form, text="Iniciar Sesion", font=("Segoe UI", 16, "bold"), bg="white", fg="#1B3A5C").pack(pady=(0, 20))

        tk.Label(frame_form, text="Usuario", font=("Segoe UI", 10), bg="white", fg="#555").pack(anchor="w")
        self.var_usuario = tk.StringVar()
        self.entry_usuario = tk.Entry(frame_form, textvariable=self.var_usuario, font=("Segoe UI", 11), relief="solid", bd=1, width=28)
        self.entry_usuario.pack(pady=(3, 12), ipady=6)
        self.entry_usuario.focus_set()

        tk.Label(frame_form, text="Contrasena", font=("Segoe UI", 10), bg="white", fg="#555").pack(anchor="w")
        self.var_password = tk.StringVar()
        self.entry_password = tk.Entry(frame_form, textvariable=self.var_password, font=("Segoe UI", 11), relief="solid", bd=1, width=28, show="*")
        self.entry_password.pack(pady=(3, 5), ipady=6)
        self.entry_password.bind("<Return>", lambda e: self.iniciar_sesion())

        self.lbl_error = tk.Label(frame_form, text="", font=("Segoe UI", 9), bg="white", fg="#E74C3C")
        self.lbl_error.pack(pady=(5, 10))

        tk.Button(frame_form, text="Entrar", command=self.iniciar_sesion, font=("Segoe UI", 11, "bold"), bg="#1B3A5C", fg="white", relief="flat", cursor="hand2", width=24, pady=8).pack()

        tk.Frame(frame_form, bg="#DDDDDD", height=1).pack(fill="x", pady=18)

        tk.Label(frame_form, text="No tienes una cuenta?", font=("Segoe UI", 9), bg="white", fg="#888888").pack()

        tk.Button(frame_form, text="Registrarse", command=self.abrir_registro, font=("Segoe UI", 10, "bold"), bg="#27AE60", fg="white", relief="flat", cursor="hand2", width=24, pady=6).pack(pady=(6, 0))

    def iniciar_sesion(self):
        usuario  = self.var_usuario.get().strip()
        password = self.var_password.get().strip()

        if not usuario or not password:
            self.lbl_error.config(text="Por favor completa todos los campos.")
            return

        password_cifrada = self.cifrar_password(password)

        try:
            self.cursor.execute(
                "SELECT id, nombre, rol FROM usuarios WHERE usuario=? AND password=?",
                (usuario, password_cifrada)
            )
            resultado = self.cursor.fetchone()

            if resultado:
                self.login_exitoso  = True
                self.usuario_actual = {"id": resultado[0], "nombre": resultado[1], "rol": resultado[2]}
                self.conexion.close()
                self.root.destroy()
            else:
                self.lbl_error.config(text="Usuario o contrasena incorrectos.")
                self.var_password.set("")
                self.entry_password.focus_set()

        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Error al verificar credenciales:\n{e}")

    def abrir_registro(self):
        ventana_reg = tk.Toplevel(self.root)
        Registro(ventana_reg, self.conexion, self.cursor)

    def centrar_ventana(self):
        self.root.update_idletasks()
        ancho = self.root.winfo_width()
        alto  = self.root.winfo_height()
        x = (self.root.winfo_screenwidth()  // 2) - (ancho // 2)
        y = (self.root.winfo_screenheight() // 2) - (alto  // 2)
        self.root.geometry(f"+{x}+{y}")


class Registro:

    def __init__(self, root, conexion, cursor):
        self.root     = root
        self.conexion = conexion
        self.cursor   = cursor
        self.root.title("Crear Cuenta")
        self.root.geometry("420x560")
        self.root.resizable(False, False)
        self.root.configure(bg="white")
        self.root.grab_set()
        self.construir_interfaz()
        self.centrar_ventana()

    def cifrar_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def construir_interfaz(self):
        frame_top = tk.Frame(self.root, bg="#27AE60", height=80)
        frame_top.pack(fill="x")
        frame_top.pack_propagate(False)
        tk.Label(frame_top, text="Crear Nueva Cuenta", font=("Segoe UI", 15, "bold"), bg="#27AE60", fg="white").pack(expand=True)

        frame_form = tk.Frame(self.root, bg="white", padx=40, pady=25)
        frame_form.pack(fill="both", expand=True)

        lbl_cfg   = {"font": ("Segoe UI", 10), "bg": "white", "fg": "#555"}
        entry_cfg = {"font": ("Segoe UI", 11), "relief": "solid", "bd": 1, "width": 28}

        tk.Label(frame_form, text="Nombre completo *", **lbl_cfg).pack(anchor="w")
        self.var_nombre = tk.StringVar()
        tk.Entry(frame_form, textvariable=self.var_nombre, **entry_cfg).pack(pady=(3, 12), ipady=6)

        tk.Label(frame_form, text="Usuario *", **lbl_cfg).pack(anchor="w")
        self.var_usuario = tk.StringVar()
        tk.Entry(frame_form, textvariable=self.var_usuario, **entry_cfg).pack(pady=(3, 12), ipady=6)

        tk.Label(frame_form, text="Contrasena *", **lbl_cfg).pack(anchor="w")
        self.var_password = tk.StringVar()
        tk.Entry(frame_form, textvariable=self.var_password, show="*", **entry_cfg).pack(pady=(3, 12), ipady=6)

        tk.Label(frame_form, text="Confirmar contrasena *", **lbl_cfg).pack(anchor="w")
        self.var_confirmar = tk.StringVar()
        tk.Entry(frame_form, textvariable=self.var_confirmar, show="*", **entry_cfg).pack(pady=(3, 5), ipady=6)

        self.lbl_error = tk.Label(frame_form, text="", font=("Segoe UI", 9), bg="white", fg="#E74C3C", wraplength=300)
        self.lbl_error.pack(pady=(5, 10))

        tk.Button(frame_form, text="Crear Cuenta", command=self.registrar, font=("Segoe UI", 11, "bold"), bg="#27AE60", fg="white", relief="flat", cursor="hand2", width=24, pady=8).pack()
        tk.Button(frame_form, text="Cancelar", command=self.root.destroy, font=("Segoe UI", 10), bg="#EEEEEE", fg="#555", relief="flat", cursor="hand2", width=24, pady=6).pack(pady=(8, 0))

    def registrar(self):
        nombre    = self.var_nombre.get().strip()
        usuario   = self.var_usuario.get().strip()
        password  = self.var_password.get().strip()
        confirmar = self.var_confirmar.get().strip()

        if not nombre or not usuario or not password or not confirmar:
            self.lbl_error.config(text="Todos los campos son obligatorios.")
            return
        if len(usuario) < 4:
            self.lbl_error.config(text="El usuario debe tener al menos 4 caracteres.")
            return
        if len(password) < 6:
            self.lbl_error.config(text="La contrasena debe tener al menos 6 caracteres.")
            return
        if password != confirmar:
            self.lbl_error.config(text="Las contrasenas no coinciden.")
            self.var_confirmar.set("")
            return

        try:
            password_cifrada = self.cifrar_password(password)
            self.cursor.execute(
                "INSERT INTO usuarios (usuario, password, rol, nombre) VALUES (?, ?, ?, ?)",
                (usuario, password_cifrada, "vendedor", nombre)
            )
            self.conexion.commit()
            messagebox.showinfo("Cuenta creada", f"Cuenta creada exitosamente.\nYa puedes iniciar sesion con el usuario '{usuario}'.")
            self.root.destroy()
        except sqlite3.IntegrityError:
            self.lbl_error.config(text=f"El usuario '{usuario}' ya existe. Elige otro.")
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo crear la cuenta:\n{e}")

    def centrar_ventana(self):
        self.root.update_idletasks()
        ancho = self.root.winfo_width()
        alto  = self.root.winfo_height()
        x = (self.root.winfo_screenwidth()  // 2) - (ancho // 2)
        y = (self.root.winfo_screenheight() // 2) - (alto  // 2)
        self.root.geometry(f"+{x}+{y}")


class GestionInventarios:

    def __init__(self, root, usuario):
        self.root = root
        self.usuario = usuario
        self.root.title("Gestion de Inventarios")
        self.root.geometry("1100x700")
        self.root.resizable(True, True)
        self.root.configure(bg="#F0F4F8")
        self.id_seleccionado = None
        self.conectar_base_de_datos()
        self.construir_estilos()
        self.construir_interfaz()
        self.cargar_tabla()

    def conectar_base_de_datos(self):
        try:
            ruta_db = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inventario.db")
            self.conexion = sqlite3.connect(ruta_db)
            self.cursor = self.conexion.cursor()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo conectar a la base de datos:\n{e}")
            self.root.destroy()

    def construir_estilos(self):
        self.estilo = ttk.Style()
        self.estilo.theme_use("clam")
        self.COLOR_TABLA_PAR   = "#FFFFFF"
        self.COLOR_TABLA_IMPAR = "#EBF5FB"
        self.estilo.configure("Treeview", background=self.COLOR_TABLA_PAR, foreground="#2C3E50", rowheight=28, fieldbackground=self.COLOR_TABLA_PAR, font=("Segoe UI", 10))
        self.estilo.configure("Treeview.Heading", background="#1B3A5C", foreground="white", font=("Segoe UI", 10, "bold"), relief="flat")
        self.estilo.map("Treeview", background=[("selected", "#2980B9")], foreground=[("selected", "white")])
        self.estilo.configure("Guardar.TButton",  background="#1B3A5C", foreground="white", font=("Segoe UI", 10, "bold"), padding=8)
        self.estilo.configure("Eliminar.TButton", background="#E74C3C", foreground="white", font=("Segoe UI", 10, "bold"), padding=8)
        self.estilo.configure("Limpiar.TButton",  background="#27AE60", foreground="white", font=("Segoe UI", 10, "bold"), padding=8)
        self.estilo.map("Guardar.TButton",  background=[("active", "#2E5F8A")])
        self.estilo.map("Eliminar.TButton", background=[("active", "#C0392B")])
        self.estilo.map("Limpiar.TButton",  background=[("active", "#229954")])

    def construir_interfaz(self):
        frame_cabecera = tk.Frame(self.root, bg="#1B3A5C", height=65)
        frame_cabecera.pack(fill="x")
        frame_cabecera.pack_propagate(False)

        tk.Label(frame_cabecera, text="Gestion de Inventarios", font=("Segoe UI", 16, "bold"), bg="#1B3A5C", fg="white").pack(side="left", padx=20, pady=12)

        frame_usuario = tk.Frame(frame_cabecera, bg="#1B3A5C")
        frame_usuario.pack(side="right", padx=20)

        tk.Label(frame_usuario, text=f"Usuario: {self.usuario['nombre']}  |  {self.usuario['rol'].capitalize()}", font=("Segoe UI", 10), bg="#1B3A5C", fg="#AED6F1").pack(side="left", pady=5)
        tk.Button(frame_usuario, text="Cerrar sesion", command=self.cerrar_sesion, font=("Segoe UI", 9), bg="#E74C3C", fg="white", relief="flat", cursor="hand2", padx=6, pady=3).pack(side="left", padx=(15, 0))

        frame_main = tk.Frame(self.root, bg="#F0F4F8")
        frame_main.pack(fill="both", expand=True, padx=15, pady=15)

        self.construir_formulario(frame_main)
        self.construir_panel_tabla(frame_main)

    def construir_formulario(self, parent):
        frame_form = tk.LabelFrame(parent, text="  Formulario de Producto  ", font=("Segoe UI", 11, "bold"), bg="#F0F4F8", fg="#1B3A5C", bd=2, relief="groove", padx=15, pady=15)
        frame_form.pack(side="left", fill="y", padx=(0, 10))

        lbl_font  = ("Segoe UI", 10)
        entry_cfg = {"font": ("Segoe UI", 10), "width": 26, "relief": "solid", "bd": 1}

        tk.Label(frame_form, text="Nombre *", font=lbl_font, bg="#F0F4F8", fg="#555").grid(row=0, column=0, sticky="w", pady=(5, 2))
        self.var_nombre = tk.StringVar()
        self.entry_nombre = tk.Entry(frame_form, textvariable=self.var_nombre, **entry_cfg)
        self.entry_nombre.grid(row=1, column=0, pady=(0, 10), ipady=4)

        tk.Label(frame_form, text="Categoria *", font=lbl_font, bg="#F0F4F8", fg="#555").grid(row=2, column=0, sticky="w", pady=(5, 2))
        self.var_categoria = tk.StringVar()
        self.combo_categoria = ttk.Combobox(frame_form, textvariable=self.var_categoria, values=["Electronica", "Ropa", "Alimentos", "Herramientas", "Hogar", "Oficina", "Juguetes", "Otro"], font=("Segoe UI", 10), width=25)
        self.combo_categoria.grid(row=3, column=0, pady=(0, 10), ipady=4)

        tk.Label(frame_form, text="Cantidad *", font=lbl_font, bg="#F0F4F8", fg="#555").grid(row=4, column=0, sticky="w", pady=(5, 2))
        self.var_cantidad = tk.StringVar()
        self.entry_cantidad = tk.Entry(frame_form, textvariable=self.var_cantidad, **entry_cfg)
        self.entry_cantidad.grid(row=5, column=0, pady=(0, 10), ipady=4)

        tk.Label(frame_form, text="Precio ($) *", font=lbl_font, bg="#F0F4F8", fg="#555").grid(row=6, column=0, sticky="w", pady=(5, 2))
        self.var_precio = tk.StringVar()
        self.entry_precio = tk.Entry(frame_form, textvariable=self.var_precio, **entry_cfg)
        self.entry_precio.grid(row=7, column=0, pady=(0, 20), ipady=4)

        self.lbl_modo = tk.Label(frame_form, text="", font=("Segoe UI", 9, "italic"), bg="#F0F4F8", fg="#E67E22")
        self.lbl_modo.grid(row=8, column=0, pady=(0, 10))

        ttk.Button(frame_form, text="Guardar",  style="Guardar.TButton",  command=self.guardar_producto).grid(row=9,  column=0, sticky="ew", pady=4)
        ttk.Button(frame_form, text="Eliminar", style="Eliminar.TButton", command=self.eliminar_producto).grid(row=10, column=0, sticky="ew", pady=4)
        ttk.Button(frame_form, text="Limpiar",  style="Limpiar.TButton",  command=self.limpiar_formulario).grid(row=11, column=0, sticky="ew", pady=4)

        frame_alerta = tk.Frame(frame_form, bg="#FADBD8", bd=1, relief="solid")
        frame_alerta.grid(row=12, column=0, sticky="ew", pady=(20, 0), ipady=5, ipadx=5)
        tk.Label(frame_alerta, text="Filas en rojo = Stock bajo\n(menos de 5 unidades)", font=("Segoe UI", 9), bg="#FADBD8", fg="#922B21", justify="left").pack(padx=5)

    def construir_panel_tabla(self, parent):
        frame_derecho = tk.Frame(parent, bg="#F0F4F8")
        frame_derecho.pack(side="right", fill="both", expand=True)

        frame_buscar = tk.Frame(frame_derecho, bg="#F0F4F8")
        frame_buscar.pack(fill="x", pady=(0, 10))

        tk.Label(frame_buscar, text="Buscar:", font=("Segoe UI", 10, "bold"), bg="#F0F4F8", fg="#1B3A5C").pack(side="left", padx=(0, 8))
        self.var_buscar = tk.StringVar()
        self.var_buscar.trace("w", lambda *args: self.filtrar_tabla())
        tk.Entry(frame_buscar, textvariable=self.var_buscar, font=("Segoe UI", 10), width=35, relief="solid", bd=1).pack(side="left", ipady=5)
        tk.Button(frame_buscar, text="X", command=lambda: self.var_buscar.set(""), font=("Segoe UI", 10), bg="#BDC3C7", fg="white", relief="flat", cursor="hand2", padx=8).pack(side="left", padx=5)

        frame_tabla = tk.Frame(frame_derecho, bg="#F0F4F8")
        frame_tabla.pack(fill="both", expand=True)

        columnas = ("ID", "Nombre", "Categoria", "Cantidad", "Precio")
        self.tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings", selectmode="browse")

        self.tabla.heading("ID",        text="ID")
        self.tabla.heading("Nombre",    text="Nombre")
        self.tabla.heading("Categoria", text="Categoria")
        self.tabla.heading("Cantidad",  text="Cantidad")
        self.tabla.heading("Precio",    text="Precio ($)")

        self.tabla.column("ID",        width=50,  anchor="center")
        self.tabla.column("Nombre",    width=230, anchor="w")
        self.tabla.column("Categoria", width=130, anchor="center")
        self.tabla.column("Cantidad",  width=90,  anchor="center")
        self.tabla.column("Precio",    width=110, anchor="center")

        self.tabla.tag_configure("par",        background=self.COLOR_TABLA_PAR)
        self.tabla.tag_configure("impar",      background=self.COLOR_TABLA_IMPAR)
        self.tabla.tag_configure("stock_bajo", background="#FADBD8", foreground="#922B21")

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical",   command=self.tabla.yview)
        scroll_x = ttk.Scrollbar(frame_tabla, orient="horizontal", command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        scroll_y.pack(side="right", fill="y")
        self.tabla.pack(fill="both", expand=True)
        scroll_x.pack(fill="x")

        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar_fila)

        self.var_estado = tk.StringVar(value="Listo.")
        tk.Label(frame_derecho, textvariable=self.var_estado, font=("Segoe UI", 9), bg="#D5D8DC", fg="#2C3E50", anchor="w", padx=10).pack(fill="x", pady=(8, 0), ipady=3)

    def cargar_tabla(self, filtro=""):
        try:
            for item in self.tabla.get_children():
                self.tabla.delete(item)

            self.cursor.execute(
                "SELECT id, nombre, categoria, cantidad, precio FROM productos WHERE nombre LIKE ? ORDER BY nombre",
                (f"%{filtro}%",)
            )
            registros = self.cursor.fetchall()

            for indice, fila in enumerate(registros):
                id_, nombre, categoria, cantidad, precio = fila
                precio_fmt = f"$ {precio:,.2f}"
                if cantidad < 5:
                    tag = "stock_bajo"
                elif indice % 2 == 0:
                    tag = "par"
                else:
                    tag = "impar"
                self.tabla.insert("", "end", values=(id_, nombre, categoria, cantidad, precio_fmt), tags=(tag,))

            total = len(registros)
            alerta = "Hay productos con stock bajo." if any(r[3] < 5 for r in registros) else ""
            self.var_estado.set(f"{total} producto(s) encontrado(s).  {alerta}")

        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo leer la base de datos:\n{e}")

    def guardar_producto(self):
        datos = self.validar_campos()
        if datos is None:
            return
        nombre, categoria, cantidad, precio = datos
        try:
            if self.id_seleccionado is None:
                self.cursor.execute("INSERT INTO productos (nombre, categoria, cantidad, precio) VALUES (?, ?, ?, ?)", (nombre, categoria, cantidad, precio))
                messagebox.showinfo("Exito", f"Producto '{nombre}' registrado.")
            else:
                self.cursor.execute("UPDATE productos SET nombre=?, categoria=?, cantidad=?, precio=? WHERE id=?", (nombre, categoria, cantidad, precio, self.id_seleccionado))
                messagebox.showinfo("Actualizado", f"Producto '{nombre}' actualizado.")
            self.conexion.commit()
            self.limpiar_formulario()
            self.cargar_tabla()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo guardar:\n{e}")

    def eliminar_producto(self):
        seleccion = self.tabla.focus()
        if not seleccion:
            messagebox.showwarning("Sin seleccion", "Selecciona un producto de la tabla.")
            return
        nombre_producto = self.tabla.item(seleccion)["values"][1]
        confirmar = messagebox.askyesno("Confirmar", f"Eliminar '{nombre_producto}'?")
        if confirmar:
            try:
                self.cursor.execute("DELETE FROM productos WHERE id=?", (self.id_seleccionado,))
                self.conexion.commit()
                messagebox.showinfo("Eliminado", f"Producto '{nombre_producto}' eliminado.")
                self.limpiar_formulario()
                self.cargar_tabla()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"No se pudo eliminar:\n{e}")

    def seleccionar_fila(self, event):
        seleccion = self.tabla.focus()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion)["values"]
        self.id_seleccionado = valores[0]
        self.var_nombre.set(valores[1])
        self.var_categoria.set(valores[2])
        self.var_cantidad.set(valores[3])
        self.var_precio.set(str(valores[4]).replace("$", "").replace(",", "").strip())
        self.lbl_modo.config(text=f"Editando ID #{self.id_seleccionado}")

    def filtrar_tabla(self):
        self.cargar_tabla(filtro=self.var_buscar.get())

    def validar_campos(self):
        nombre       = self.var_nombre.get().strip()
        categoria    = self.var_categoria.get().strip()
        cantidad_str = self.var_cantidad.get().strip()
        precio_str   = self.var_precio.get().strip()

        if not nombre or not categoria or not cantidad_str or not precio_str:
            messagebox.showwarning("Campos incompletos", "Todos los campos son obligatorios.")
            return None
        try:
            cantidad = int(cantidad_str)
            if cantidad < 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "La cantidad debe ser un numero entero positivo.")
            self.entry_cantidad.focus_set()
            return None
        try:
            precio = float(precio_str)
            if precio < 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "El precio debe ser un numero decimal positivo.")
            self.entry_precio.focus_set()
            return None
        return nombre, categoria, cantidad, precio

    def limpiar_formulario(self):
        self.var_nombre.set("")
        self.var_categoria.set("")
        self.var_cantidad.set("")
        self.var_precio.set("")
        self.id_seleccionado = None
        self.lbl_modo.config(text="")
        for item in self.tabla.selection():
            self.tabla.selection_remove(item)
        self.entry_nombre.focus_set()

    def cerrar_sesion(self):
        confirmar = messagebox.askyesno("Cerrar sesion", "Deseas cerrar sesion y volver al login?")
        if confirmar:
            self.conexion.close()
            self.root.destroy()
            iniciar_aplicacion()

    def al_cerrar(self):
        if hasattr(self, 'conexion') and self.conexion:
            self.conexion.close()
        self.root.destroy()


def iniciar_aplicacion():
    ventana_login = tk.Tk()
    login = Login(ventana_login)
    ventana_login.mainloop()

    if login.login_exitoso:
        ventana_app = tk.Tk()
        app = GestionInventarios(ventana_app, login.usuario_actual)
        ventana_app.protocol("WM_DELETE_WINDOW", app.al_cerrar)

        ventana_app.update_idletasks()
        ancho = ventana_app.winfo_width()
        alto  = ventana_app.winfo_height()
        x = (ventana_app.winfo_screenwidth()  // 2) - (ancho // 2)
        y = (ventana_app.winfo_screenheight() // 2) - (alto  // 2)
        ventana_app.geometry(f"+{x}+{y}")

        ventana_app.mainloop()


if __name__ == "__main__":
    iniciar_aplicacion()
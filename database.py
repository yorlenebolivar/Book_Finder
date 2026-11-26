
import sqlite3
import os

# Ubicación de la base de datos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "productos.db")


# Conectar con la base de datos
def conectar():
    conexion = sqlite3.connect(DB_PATH)
    return conexion


# Crear tabla de productos
def crear_tabla():

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            precio REAL NOT NULL,
            stock INTEGER NOT NULL,
            descripcion TEXT,
            imagen TEXT
        )
    """)

    # Comprobar si la columna imagen ya existe
    cursor.execute("PRAGMA table_info(productos)")

    columnas = [columna[1] for columna in cursor.fetchall()]

    # Agregar imagen si la base de datos es anterior
    if "imagen" not in columnas:

        cursor.execute("""
            ALTER TABLE productos
            ADD COLUMN imagen TEXT
        """)

    conexion.commit()
    conexion.close()


# CREATE: Registrar un libro


# CREATE: Registrar un libro reutilizando ID disponibles
def crear_producto(nombre, categoria, precio, stock, descripcion, imagen):

    conexion = conectar()
    cursor = conexion.cursor()

    # Consultar los ID existentes
    cursor.execute("""
        SELECT id FROM productos
        ORDER BY id ASC
    """)

    ids_existentes = [fila[0] for fila in cursor.fetchall()]

    # Buscar el ID disponible más pequeño
    nuevo_id = 1

    for id_existente in ids_existentes:

        if id_existente == nuevo_id:
            nuevo_id += 1

        elif id_existente > nuevo_id:
            break

    # Insertar el libro utilizando el ID disponible
    cursor.execute("""
        INSERT INTO productos
        (id, nombre, categoria, precio, stock, descripcion, imagen)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        nuevo_id,
        nombre,
        categoria,
        precio,
        stock,
        descripcion,
        imagen
    ))

    conexion.commit()
    conexion.close()



# READ: Consultar todos los libros
def obtener_productos():

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT * FROM productos
        ORDER BY nombre ASC
    """)

    productos = cursor.fetchall()

    conexion.close()

    return productos


# UPDATE: Modificar un libro

def modificar_producto(id, nombre, categoria, precio, stock, descripcion, imagen):

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE productos
        SET nombre=?, categoria=?, precio=?,
            stock=?, descripcion=?, imagen=?
        WHERE id=?
    """, (
        nombre,
        categoria,
        precio,
        stock,
        descripcion,
        imagen,
        id
    ))

    conexion.commit()
    conexion.close()


# DELETE: Eliminar un libro

# DELETE: Eliminar un libro
def eliminar_producto(id):

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        DELETE FROM productos
        WHERE id = ?
    """, (id,))

    eliminado = cursor.rowcount > 0

    conexion.commit()
    conexion.close()

    return eliminado

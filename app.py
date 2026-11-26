import streamlit as st
import pandas as pd
import os
import uuid

import database as db


# ==========================================
# CONFIGURACIÓN
# ==========================================

st.set_page_config(
    page_title="Book Finder",
    page_icon="📚",
    layout="wide"
)

# Rutas del proyecto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CARPETA_IMAGENES = os.path.join(BASE_DIR, "imagenes")

# Crear carpeta de imágenes
os.makedirs(CARPETA_IMAGENES, exist_ok=True)

# Crear tabla
db.crear_tabla()


# ==========================================
# GÉNEROS LITERARIOS
# ==========================================

GENEROS = [
    "Fantasía",
    "Ciencia ficción",
    "Romance",
    "Misterio",
    "Terror",
    "Thriller",
    "Novela histórica",
    "Novela contemporánea",
    "Drama",
    "Aventura",
    "Poesía",
    "Biografía",
    "Desarrollo personal",
    "Infantil",
    "Juvenil",
    "Académico",
    "Otros"
]


# ==========================================
# FUNCIONES PARA LAS IMÁGENES
# ==========================================


# ==========================================
# FUNCIONES PARA LAS IMÁGENES
# ==========================================

def guardar_imagen(archivo):

    if archivo is None:
        return None

    extension = os.path.splitext(archivo.name)[1].lower()

    nombre_archivo = f"{uuid.uuid4().hex}{extension}"

    ruta = os.path.join(CARPETA_IMAGENES, nombre_archivo)

    with open(ruta, "wb") as f:
        f.write(archivo.getbuffer())

    # Guardar una ruta relativa en SQLite
    return os.path.join("imagenes", nombre_archivo)


def resolver_imagen(ruta):

    if not ruta:
        return None

    # Compatibilidad con las rutas absolutas antiguas
    if os.path.isabs(ruta):
        nombre_archivo = os.path.basename(ruta)
        ruta = os.path.join("imagenes", nombre_archivo)

    return os.path.join(BASE_DIR, ruta)


def eliminar_imagen(ruta):

    ruta_completa = resolver_imagen(ruta)

    if ruta_completa and os.path.isfile(ruta_completa):
        os.remove(ruta_completa)


# ==========================================
# ENCABEZADO
# ==========================================

st.title("📚 BOOK FINDER")

st.write("Sistema de búsqueda y gestión de libros")

st.divider()


# ==========================================
# MENÚ LATERAL
# ==========================================

opcion = st.sidebar.selectbox(
    "Selecciona una opción",
    [
        "Buscar libros",
        "Crear libro",
        "Modificar libro",
        "Eliminar libro"
    ]
)


# ==========================================
# CREATE: CREAR LIBRO
# ==========================================


if opcion == "Crear libro":

    st.header("➕ Registrar nuevo libro")

    with st.form("formulario_crear", clear_on_submit=False):

        nombre = st.text_input("Título del libro")

        categoria = st.selectbox(
            "Género literario",
            ["Selecciona un género"] + GENEROS
        )

        # Se usan campos de texto para poder detectar si el usuario
        # dejó el precio o el stock sin diligenciar.
        precio_texto = st.text_input(
            "Precio",
            placeholder="Escribe el precio del libro"
        )

        stock_texto = st.text_input(
            "Cantidad disponible",
            placeholder="Escribe la cantidad disponible"
        )

        descripcion = st.text_area(
            "Descripción del libro"
        )

        imagen = st.file_uploader(
            "Subir portada del libro",
            type=["jpg", "jpeg", "png", "webp"]
        )

        guardar = st.form_submit_button(
            "📚 Guardar libro"
        )

    if guardar:

        errores = []

        # Validar título
        if not nombre.strip():
            errores.append("Debes ingresar el título del libro.")

        # Validar género
        if categoria == "Selecciona un género":
            errores.append("Debes seleccionar un género literario.")

        # Validar precio
        precio = None
        if not precio_texto.strip():
            errores.append("Debes ingresar el precio del libro.")
        else:
            try:
                precio = float(precio_texto.replace(",", "."))
                if precio <= 0:
                    errores.append("El precio debe ser mayor que cero.")
            except ValueError:
                errores.append("El precio debe ser un número válido.")

        # Validar cantidad disponible
        stock = None
        if not stock_texto.strip():
            errores.append("Debes ingresar la cantidad disponible.")
        else:
            try:
                # Se exige un número entero igual o mayor que cero.
                if not stock_texto.strip().isdigit():
                    raise ValueError
                stock = int(stock_texto)
            except ValueError:
                errores.append("La cantidad disponible debe ser un número entero igual o mayor que cero.")

        # Validar descripción
        if not descripcion.strip():
            errores.append("Debes ingresar la descripción del libro.")

        # Validar portada
        if imagen is None:
            errores.append("Debes subir la portada del libro.")

        # Si hay errores, se muestran y no se guarda nada en la base de datos.
        if errores:
            for error in errores:
                st.error(error)

        else:
            ruta_imagen = guardar_imagen(imagen)

            db.crear_producto(
                nombre.strip(),
                categoria,
                precio,
                stock,
                descripcion.strip(),
                ruta_imagen
            )

            st.success(
                f"¡{nombre.strip()} se registró correctamente!"
            )



# ==========================================
# READ: BUSCAR LIBROS
# ==========================================

elif opcion == "Buscar libros":

    st.header("🔍 Buscar libros")

    productos = db.obtener_productos()

    if productos:

        df = pd.DataFrame(
            productos,
            columns=[
                "ID",
                "Título",
                "Género",
                "Precio",
                "Stock",
                "Descripción",
                "Imagen"
            ]
        )

        # Campo de búsqueda
        busqueda = st.text_input(
            "Buscar por título o género literario"
        )

        if busqueda:

            df = df[
                df["Título"].str.contains(
                    busqueda,
                    case=False,
                    na=False
                )
                |
                df["Género"].str.contains(
                    busqueda,
                    case=False,
                    na=False
                )
            ]

        st.write(
            f"Libros encontrados: {len(df)}"
        )

        st.divider()

        # Mostrar libros en tarjetas de tres columnas
        for inicio in range(0, len(df), 3):

            columnas = st.columns(3)

            for columna, (_, libro) in zip(
                columnas,
                df.iloc[inicio:inicio+3].iterrows()
            ):

                with columna:

                    with st.container(border=True):

                        # Portada
                        ruta = libro["Imagen"]

                        ruta_completa = resolver_imagen(ruta)

                        if ruta_completa and os.path.isfile(ruta_completa):

                            st.image(
                                ruta_completa,
                                use_container_width=True
                            )
                        else:
                            st.info("Sin portada disponible")

                        

                        # Información del libro
                        st.subheader(libro["Título"])

                        st.write(
                            "**Género:**",
                            libro["Género"]
                        )

                        st.write(
                            f"**Precio:** ${libro['Precio']:,.0f}"
                        )

                        st.write(
                            f"**Stock:** {libro['Stock']}"
                        )

                        st.caption(
                            libro["Descripción"] or ""
                        )

                        st.caption(
                            f"ID: {libro['ID']}"
                        )

    else:

        st.info("Todavía no hay libros registrados")


# ==========================================
# UPDATE: MODIFICAR LIBRO
# ==========================================

elif opcion == "Modificar libro":

    st.header("✏️ Modificar libro")

    productos = db.obtener_productos()

    if productos:

        ids = [p[0] for p in productos]

        id_seleccionado = st.selectbox(
            "Selecciona el ID del libro",
            ids
        )

        # Encontrar el libro seleccionado
        libro = next(
            p for p in productos
            if p[0] == id_seleccionado
        )

        st.subheader("Portada actual")

        # Mostrar imagen actual
        ruta_completa = resolver_imagen(libro[6])

        if ruta_completa and os.path.isfile(ruta_completa):
            st.image(ruta_completa, width=250)


        else:

            st.info("Este libro no tiene portada")

        st.divider()

        # Datos del libro
        nombre = st.text_input(
            "Título del libro",
            value=libro[1]
        )

        # Compatibilidad con categorías anteriores
        indice_genero = (
            GENEROS.index(libro[2])
            if libro[2] in GENEROS
            else 0
        )

        categoria = st.selectbox(
            "Género literario",
            GENEROS,
            index=indice_genero
        )

        precio = st.number_input(
            "Precio",
            min_value=0.0,
            value=float(libro[3]),
            step=1000.0
        )

        stock = st.number_input(
            "Cantidad disponible",
            min_value=0,
            value=int(libro[4]),
            step=1
        )

        descripcion = st.text_area(
            "Descripción",
            value=libro[5] or ""
        )

        nueva_imagen = st.file_uploader(
            "Cambiar portada",
            type=["jpg", "jpeg", "png", "webp"],
            key=f"imagen_editar_{id_seleccionado}"
        )

        # Vista previa de la nueva portada
        if nueva_imagen is not None:

            st.image(
                nueva_imagen,
                caption="Nueva portada",
                width=250
            )

        if st.button("Actualizar libro"):

            errores = []

            # Validar título
            if not nombre.strip():
                errores.append("El título no puede estar vacío.")

            # Validar género
            if not categoria or categoria not in GENEROS:
                errores.append("Debes seleccionar un género literario.")

            # Validar precio
            if precio <= 0:
                errores.append("El precio debe ser mayor que cero.")

            # Validar descripción
            if not descripcion.strip():
                errores.append("La descripción no puede estar vacía.")

            # No se exige subir otra portada: se conserva la portada actual
            # si el usuario no selecciona una nueva.

            if errores:
                for error in errores:
                    st.error(error)

            else:

                # Si se subió una nueva imagen
                if nueva_imagen is not None:

                    ruta_imagen = guardar_imagen(nueva_imagen)

                else:

                    # Conservar la imagen anterior
                    ruta_imagen = libro[6]

                # Actualizar base de datos
                db.modificar_producto(
                    id_seleccionado,
                    nombre.strip(),
                    categoria,
                    precio,
                    stock,
                    descripcion.strip(),
                    ruta_imagen
                )

                # Eliminar la imagen anterior si fue reemplazada
                if nueva_imagen is not None:

                    if libro[6] != ruta_imagen:
                        eliminar_imagen(libro[6])

                st.success("¡Libro actualizado correctamente!")

    else:

        st.info("No hay libros para modificar")


# ==========================================
# DELETE: ELIMINAR LIBRO
# ==========================================


elif opcion == "Eliminar libro":

    st.header("🗑️ Eliminar libro")

    productos = db.obtener_productos()

    if productos:

        ids = [p[0] for p in productos]

        id_seleccionado = st.selectbox(
            "Selecciona el libro que deseas eliminar",
            ids
        )

        libro = next(
            p for p in productos
            if p[0] == id_seleccionado
        )

        st.subheader(libro[1])

        # Mostrar portada
        ruta_completa = resolver_imagen(libro[6])

        if ruta_completa and os.path.isfile(ruta_completa):
             st.image(ruta_completa, width=200)

        else:

            st.info("Este libro no tiene portada")

        st.warning(
            f"Vas a eliminar el libro: {libro[1]}"
        )

        confirmar = st.checkbox(
            "Confirmo que deseo eliminar este libro"
        )

        if st.button("Eliminar libro"):

            if confirmar:

                # Primero eliminar el registro de SQLite
                eliminado = db.eliminar_producto(id_seleccionado)

                if eliminado:

                    # Después eliminar el archivo de imagen
                    eliminar_imagen(libro[6])

                    st.success(
                        "Libro y fotografía eliminados correctamente"
                    )

                else:

                    st.error(
                        "No se encontró el libro para eliminar"
                    )

            else:

                st.error(
                    "Debes confirmar la eliminación"
                )

    else:

        st.info("No hay libros registrados")
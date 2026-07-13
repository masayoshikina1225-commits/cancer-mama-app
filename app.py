import pickle
import unicodedata
from pathlib import Path

import streamlit as st
from Orange.data import ContinuousVariable, DiscreteVariable, Domain, Table


# ============================================================
# CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="Clasificación de supervivencia",
    page_icon="🎗️",
    layout="centered"
)

CARPETA_APP = Path(__file__).resolve().parent

# Verifica que este sea exactamente el nombre del archivo
RUTA_MODELO = CARPETA_APP / "MODELO_RF_NUEVO.pkcls"


# ============================================================
# CARGAR MODELO
# ============================================================

@st.cache_resource
def cargar_modelo():
    if not RUTA_MODELO.exists():
        raise FileNotFoundError(
            f"No se encontró el modelo: {RUTA_MODELO.name}"
        )

    with open(RUTA_MODELO, "rb") as archivo:
        return pickle.load(archivo)


try:
    modelo = cargar_modelo()
except Exception as error:
    st.error(f"No se pudo cargar el modelo: {error}")
    st.stop()


# ============================================================
# COMPROBAR QUE SEA UN MODELO DE ORANGE
# ============================================================

if not hasattr(modelo, "domain"):
    st.error(
        "El archivo cargado no contiene el dominio de Orange. "
        "Vuelve a guardar el modelo desde el widget Save Model de Orange."
    )
    st.stop()


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def normalizar_texto(texto):
    texto = str(texto).lower().strip()

    texto = "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caracter) != "Mn"
    )

    return texto.replace(" ", "_")


def buscar_variable(posibles_nombres):
    nombres_normalizados = {
        normalizar_texto(nombre)
        for nombre in posibles_nombres
    }

    for variable in modelo.domain.attributes:
        if normalizar_texto(variable.name) in nombres_normalizados:
            return variable

    return None


def opciones_variable(variable, opciones_respaldo):
    if isinstance(variable, DiscreteVariable):
        return list(variable.values)

    return opciones_respaldo


def valor_para_variable(variable, valores_usuario):
    nombre = normalizar_texto(variable.name)

    equivalencias = {
        "edad": valores_usuario["edad"],
        "age": valores_usuario["edad"],

        "sexo": valores_usuario["sexo"],
        "gender": valores_usuario["sexo"],

        "proteina_1": valores_usuario["proteina_1"],
        "protein1": valores_usuario["proteina_1"],
        "protein_1": valores_usuario["proteina_1"],

        "proteina_2": valores_usuario["proteina_2"],
        "protein2": valores_usuario["proteina_2"],
        "protein_2": valores_usuario["proteina_2"],

        "proteina_3": valores_usuario["proteina_3"],
        "protein3": valores_usuario["proteina_3"],
        "protein_3": valores_usuario["proteina_3"],

        "proteina_4": valores_usuario["proteina_4"],
        "protein4": valores_usuario["proteina_4"],
        "protein_4": valores_usuario["proteina_4"],

        "tumor_estadio": valores_usuario["tumor_estadio"],
        "tumour_stage": valores_usuario["tumor_estadio"],
        "tumor_stage": valores_usuario["tumor_estadio"],

        "histologia": valores_usuario["histologia"],
        "histology": valores_usuario["histologia"],

        "estado_er": valores_usuario["estado_er"],
        "er_status": valores_usuario["estado_er"],
        "er_status_": valores_usuario["estado_er"],

        "estado_pr": valores_usuario["estado_pr"],
        "pr_status": valores_usuario["estado_pr"],
        "pr_status_": valores_usuario["estado_pr"],

        "estado_her2": valores_usuario["estado_her2"],
        "her2_status": valores_usuario["estado_her2"],
        "her2_status_": valores_usuario["estado_her2"],

        "tipo_cirugia": valores_usuario["tipo_cirugia"],
        "surgery_type": valores_usuario["tipo_cirugia"],
    }

    if nombre not in equivalencias:
        raise ValueError(
            f"No se reconoce la variable del modelo: {variable.name}"
        )

    return equivalencias[nombre]


# ============================================================
# IDENTIFICAR VARIABLES DEL MODELO
# ============================================================

variable_sexo = buscar_variable(["Sexo", "Gender"])

variable_tumor = buscar_variable([
    "Tumor_Estadio",
    "Tumour_Stage",
    "Tumor_Stage"
])

variable_histologia = buscar_variable([
    "Histologia",
    "Histology"
])

variable_er = buscar_variable([
    "Estado_ER",
    "ER status",
    "ER_Status"
])

variable_pr = buscar_variable([
    "Estado_PR",
    "PR status",
    "PR_Status"
])

variable_her2 = buscar_variable([
    "Estado_HER2",
    "HER2 status",
    "HER2_Status"
])

variable_cirugia = buscar_variable([
    "Tipo_cirugía",
    "Tipo_cirugia",
    "Surgery_type"
])


# ============================================================
# INTERFAZ
# ============================================================

st.title("🎗️ Clasificación de Supervivencia del Paciente")

st.write(
    """
    Complete la información clínica y biológica del paciente.
    El modelo Random Forest entrenado en Orange realizará la clasificación.
    """
)

st.warning(
    "Esta herramienta es únicamente académica y no reemplaza "
    "una evaluación médica profesional."
)

st.divider()

st.header("👤 Datos del paciente")

columna_1, columna_2 = st.columns(2)

with columna_1:
    edad = st.number_input(
        "Edad",
        min_value=29,
        max_value=90,
        value=50
    )

with columna_2:
    sexo = st.selectbox(
        "Sexo",
        opciones_variable(
            variable_sexo,
            ["FEMALE", "MALE"]
        )
    )


st.header("🧬 Biomarcadores")

columna_3, columna_4 = st.columns(2)

with columna_3:
    proteina_1 = st.number_input(
        "Proteína 1",
        value=0.0,
        format="%.4f"
    )

    proteina_2 = st.number_input(
        "Proteína 2",
        value=0.0,
        format="%.4f"
    )

with columna_4:
    proteina_3 = st.number_input(
        "Proteína 3",
        value=0.0,
        format="%.4f"
    )

    proteina_4 = st.number_input(
        "Proteína 4",
        value=0.0,
        format="%.4f"
    )


st.header("🏥 Características clínicas")

tumor_estadio = st.selectbox(
    "Estadio del tumor",
    opciones_variable(
        variable_tumor,
        ["I", "II", "III"]
    )
)

histologia = st.selectbox(
    "Histología",
    opciones_variable(
        variable_histologia,
        [
            "Infiltrating Ductal Carcinoma",
            "Infiltrating Lobular Carcinoma",
            "Mucinous Carcinoma"
        ]
    )
)

columna_5, columna_6, columna_7 = st.columns(3)

with columna_5:
    estado_er = st.selectbox(
        "Estado ER",
        opciones_variable(
            variable_er,
            ["Positive", "Negative"]
        )
    )

with columna_6:
    estado_pr = st.selectbox(
        "Estado PR",
        opciones_variable(
            variable_pr,
            ["Positive", "Negative"]
        )
    )

with columna_7:
    estado_her2 = st.selectbox(
        "Estado HER2",
        opciones_variable(
            variable_her2,
            ["Positive", "Negative"]
        )
    )

tipo_cirugia = st.selectbox(
    "Tipo de cirugía",
    opciones_variable(
        variable_cirugia,
        [
            "Lumpectomy",
            "Modified Radical Mastectomy",
            "Simple Mastectomy",
            "Other"
        ]
    )
)

st.divider()


# ============================================================
# PREDICCIÓN
# ============================================================

if st.button(
    "Clasificar paciente",
    use_container_width=True
):
    valores_usuario = {
        "edad": edad,
        "sexo": sexo,
        "proteina_1": proteina_1,
        "proteina_2": proteina_2,
        "proteina_3": proteina_3,
        "proteina_4": proteina_4,
        "tumor_estadio": tumor_estadio,
        "histologia": histologia,
        "estado_er": estado_er,
        "estado_pr": estado_pr,
        "estado_her2": estado_her2,
        "tipo_cirugia": tipo_cirugia
    }

    try:
        fila = []

        for variable in modelo.domain.attributes:
            valor = valor_para_variable(
                variable,
                valores_usuario
            )

            fila.append(valor)

        # Usa las mismas variables y categorías guardadas por Orange
        dominio_entrada = Domain(
            modelo.domain.attributes
        )

        tabla_paciente = Table.from_list(
            dominio_entrada,
            [fila]
        )

        # Orange devuelve la clase y sus probabilidades
        prediccion, probabilidades = modelo(
            tabla_paciente,
            modelo.ValueProbs
        )

        indice_prediccion = int(prediccion[0])

        clase_predicha = modelo.domain.class_var.values[
            indice_prediccion
        ]

        st.header("📊 Resultado")

        if clase_predicha.lower() in ["alive", "vivo"]:
            st.success(
                f"🟢 Predicción: {clase_predicha}"
            )
        else:
            st.error(
                f"🔴 Predicción: {clase_predicha}"
            )

        st.subheader("Probabilidades")

        clases = modelo.domain.class_var.values

        for clase, probabilidad in zip(
            clases,
            probabilidades[0]
        ):
            st.write(
                f"**{clase}:** "
                f"{probabilidad * 100:.2f}%"
            )

    except Exception as error:
        st.error(
            f"No se pudo realizar la predicción: {error}"
        )
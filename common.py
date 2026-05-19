#!/usr/bin/env python3
"""
Textos localizados y utilidades compartidas entre módulos de graficado.
"""

import re
import numpy as np
from tkinter import simpledialog, messagebox

# ---------------------------------------------------------------------------
# Textos localizados
# ---------------------------------------------------------------------------
LANG = {
    "es": {
        # --- main ---
        "main_graph_title":  "Tipo de gráfica",
        "main_graph_prompt": (
            "¿Qué tipo de gráfica quieres?\n\n"
            "  sencilla  [s]  → una sola curva (perfil energético, etc.)\n"
            "  multiple  [m]  → varias columnas de datos en la misma figura\n"
            "  flexible  [f]  → 2D/3D con operaciones entre columnas\n"
        ),
        # --- carga de archivo ---
        "info_title":      "Graficador",
        "info_body":       "Selecciona el archivo de datos.",
        "cancel_title":    "Cancelado",
        "cancel_body":     "No se seleccionó ningún archivo.",
        "load_title":      "Archivo cargado",
        "col_info":        "Columnas numeradas de 1 a {n}.",
        # --- columnas ---
        "col_x_title":     "Columna X",
        "col_x_prompt":    "Columna para el eje X (1–{n}):\n  Ej: 1  ó  1_rel (relativo al mínimo de esa columna)",
        "col_y_title":     "Columna Y",
        "col_y_prompt":    "Columna para el eje Y (1–{n}):\n  Ej: 2  ó  2_rel (relativo al mínimo de esa columna)",
        # --- referencia (sencilla) ---
        "ref_info_title":  "Referencia energética",
        "ref_info_body":   (
            "Indica los puntos de los REACTIVOS (asíntota).\n"
            "Opciones:  punto | rango | min"
        ),
        "ref_mode_title":  "Modo referencia",
        "ref_mode_prompt": "  'punto'  → fila única\n  'rango'  → media de rango de filas\n  'min'    → mínimo de la curva\n(punto / rango / min):",
        "row_ini":   "Fila inicial",  "row_fin":   "Fila final",
        "row_ini_p": "Fila inicial del rango (1–{n}):",
        "row_fin_p": "Fila final del rango (1–{n}):",
        "row_ref":   "Fila de referencia",
        "row_ref_p": "Fila de los reactivos (1–{n}):",
        # --- opciones visuales ---
        "title_title":   "Título",     "title_prompt":  "Título de la gráfica:",
        "title_def":     "Gráfica",
        "xlabel_title":  "Eje X",      "xlabel_prompt": "Etiqueta del eje X:",
        "xlabel_def":    "Coordenada de reacción",
        "ylabel_title":  "Eje Y",      "ylabel_prompt": "Etiqueta del eje Y:",
        "ylabel_def":    "Valor",
        "color_title":         "Color",
        "color_prompt":        "Color de la curva (nombre o hex).\nENTER → azul por defecto.",
        "curve_label_title":   "Etiqueta de la curva",
        "curve_label_prompt":  "Etiqueta para la leyenda.\n'no' / 'none' / blanco → sin leyenda.",
        "asym_v_title":        "Asíntota vertical",
        "asym_v_prompt":       "¿Asíntota vertical?\n  0       → sin asíntota\n  X       → valor del eje X donde situarla  (ej: 2.5)",
        "asym_h_title":        "Asíntota horizontal",
        "asym_h_prompt":       "¿Asíntota horizontal?\n  0       → sin asíntota\n  X       → valor del eje Y donde situarla  (ej: -10.3)",
        "asym_h_prompt_r":     "¿Asíntota horizontal?\n  0       → sin asíntota\n  X       → valor del eje Y donde situarla  (ej: -10.3)\n  R       → en los reactivos  (E = 0)",
        "asym_label_title":    "Etiqueta asíntota",
        "asym_label_prompt":   "Etiqueta para la leyenda.\n'no' / 'none' / blanco → sin etiqueta.",
        "asym_color_title":    "Color asíntota",
        "asym_color_prompt":   "Color (nombre o hex).\nENTER → rojo por defecto.",
        # --- anotaciones (sencilla) ---
        "annot_title":   "Anotaciones R / TSi / P",
        "annot_auto":    "¿Detectar puntos críticos automáticamente? (s/n)",
        "annot_manual":  (
            "Escribe las filas para R, TS1, TS2, … P separadas por comas.\n"
            "Usa 0 para omitir R o P.\n"
            "Ejemplo: 1, 45, 90   →  R en fila 1, TS1 en 45, P en 90\n"
            "Rango válido: 1–{n}"
        ),
        "curve_label":   "Perfil energético",
        "ref_label":     "Reactivos (E = 0)",
        # --- múltiple ---
        "multi_cols_title":  "Columnas Y",
        "multi_cols_prompt": (
            "Columnas a representar como Y, separadas por comas.\n"
            "  Absoluta:  3,4,5,6\n"
            "  Relativa:  3_rel,4,5_rel,6\n"
            "Rango válido: 1–{n}"
        ),
        "multi_labels_title":  "Etiquetas de las curvas",
        "multi_labels_prompt": (
            "Etiquetas para cada curva separadas por comas\n"
            "(deja en blanco para usar 'Col N').\n"
            "Número de etiquetas: {k}"
        ),
        # --- filtro de datos ---
        "filter_title":  "Filtro de datos",
        "filter_prompt": (
            "Filas a representar (rangos separados por comas).\n"
            "  Ejemplos:  1-50          → solo filas 1 a 50\n"
            "             1-30, 60-100  → filas 1-30 y 60-100\n"
            "             25            → solo la fila 25\n"
            "  'todos' / ENTER          → mostrar todas las filas\n"
            "Rango válido: 1–{n}"
        ),
        # --- edición ---
        "invalid":       "Valor inválido",
        "invalid_msg":   "Introduce un número entre {a} y {b}.",
        "no_data":       "Sin datos",
        "no_data_msg":   "No se encontraron filas numéricas.",
        "read_error":    "Error al leer",
        "edit_title":    "Editar gráfica",
        "edit_prompt_single": (
            "¿Qué quieres modificar? (ENTER para terminar)\n\n"
            "  titulo      → cambiar título\n"
            "  xlabel      → etiqueta eje X\n"
            "  ylabel      → etiqueta eje Y\n"
            "  etiqueta    → etiqueta de la curva en la leyenda\n"
            "  color       → color de la curva\n"
            "  asintotas   → redefinir asíntotas\n"
            "  annot       → recolocar etiquetas R/TS/P\n"
            "  filtro      → seleccionar rango de datos a mostrar\n"
            "  guardar     → guardar imagen\n"
        ),
        "edit_prompt_multi": (
            "¿Qué quieres modificar? (ENTER para terminar)\n\n"
            "  titulo     → cambiar título\n"
            "  xlabel     → etiqueta eje X\n"
            "  ylabel     → etiqueta eje Y\n"
            "  asintotas  → redefinir asíntotas\n"
            "  filtro     → seleccionar rango de datos a mostrar\n"
            "  guardar    → guardar imagen\n"
        ),
        "save_title":    "Guardar imagen",
        "save_prompt":   "Nombre del archivo (sin extensión):",
        "save_def":      "grafica",
        "save_fmt":      "Formato (png / pdf / svg):",
        "save_ok":       "Imagen guardada como:\n{f}",
        "auto_found":    "Puntos críticos detectados automáticamente:\n{pts}\n\n¿Aceptar? (s/n)",
        "auto_none":     "No se detectaron máximos locales.\nSe usarán solo R y P (primer y último punto).",
        # --- flexible ---
        "flex_dim_title":       "Dimensión",
        "flex_dim_prompt":      "¿2D o 3D?\n  2 → gráfica 2D\n  3 → gráfica 3D",
        "flex_3d_type_title":   "Tipo de gráfica 3D",
        "flex_3d_type_prompt":  (
            "Tipo de visualización 3D:\n"
            "  scatter   → nube de puntos 3D\n"
            "  surface   → superficie interpolada\n"
            "  contour   → mapa de calor / curvas de nivel\n"
            "  mapa      → scatter 2D con Z representado como color de cada punto"
        ),
        "flex_axis_title":      "Eje {ax}",
        "flex_axis_prompt":     (
            "Columna o expresión para el eje {ax}.\n\n"
            "  Número puro:        2                    → columna 2\n"
            "  Relativa al mín.:   2_rel  ó  col2_rel   → col2 − min(col2)\n"
            "  Dos columnas:       col2+col3\n"
            "  Varias columnas:    col6+col4-col5-col3\n"
            "  Mezcla relativa:    col2_rel+col3\n"
            "  Con paréntesis:     (col2+col3)/(col4-col5)\n"
            "  Función:            col1*np.sin(col2)\n\n"
            "Se admite cualquier combinación de +  -  *  /  **  y funciones np.*\n"
            "Columnas disponibles: 1–{n}"
        ),
        "flex_n_curves_title":      "Número de curvas Y",
        "flex_n_curves_prompt":     "¿Cuántas curvas Y quieres representar? (mínimo 1)",
        "flex_curve_label_title":   "Etiqueta curva {i}",
        "flex_curve_label_prompt":  "Etiqueta para la curva {i} (leyenda):",
        "flex_expr_error":      "Expresión inválida",
        "flex_expr_error_msg":  "No se pudo evaluar la expresión:\n{e}",
        "flex_colormap_title":  "Mapa de color",
        "flex_colormap_prompt": (
            "Mapa de colores (ENTER → viridis):\n"
            "Ejemplos: viridis, plasma, coolwarm, jet, RdBu"
        ),
        "zlabel_title":         "Eje Z",
        "zlabel_prompt":        "Etiqueta del eje Z:",
        "zlabel_def":           "Z",
        "edit_prompt_flex_2d": (
            "¿Qué quieres modificar? (ENTER para terminar)\n\n"
            "  titulo     → cambiar título\n"
            "  xlabel     → etiqueta eje X\n"
            "  ylabel     → etiqueta eje Y\n"
            "  asintotas  → redefinir asíntotas\n"
            "  filtro     → seleccionar rango de datos a mostrar\n"
            "  guardar    → guardar imagen\n"
        ),
        "edit_prompt_flex_3d": (
            "¿Qué quieres modificar? (ENTER para terminar)\n\n"
            "  titulo     → cambiar título\n"
            "  xlabel     → etiqueta eje X\n"
            "  ylabel     → etiqueta eje Y\n"
            "  zlabel     → etiqueta eje Z\n"
            "  colormap   → cambiar mapa de color\n"
            "  tipo       → cambiar tipo de gráfica (scatter / surface / contour / mapa)\n"
            "  asintotas  → redefinir asíntotas\n"
            "  filtro     → seleccionar rango de datos a mostrar\n"
            "  guardar    → guardar imagen\n"
        ),
    },
    "en": {
        # --- main ---
        "main_graph_title":  "Graph type",
        "main_graph_prompt": (
            "Which type of graph do you want?\n\n"
            "  single    [s]  → one curve (energy profile, etc.)\n"
            "  multiple  [m]  → several data columns in the same figure\n"
            "  flexible  [f]  → 2D/3D with column operations\n"
        ),
        # --- file loading ---
        "info_title":      "Plotter",
        "info_body":       "Select the data file.",
        "cancel_title":    "Cancelled",
        "cancel_body":     "No file was selected.",
        "load_title":      "File loaded",
        "col_info":        "Columns numbered from 1 to {n}.",
        # --- columns ---
        "col_x_title":     "Column X",
        "col_x_prompt":    "Column for the X axis (1–{n}):\n  E.g.: 1  or  1_rel (relative to column minimum)",
        "col_y_title":     "Column Y",
        "col_y_prompt":    "Column for the Y axis (1–{n}):\n  E.g.: 2  or  2_rel (relative to column minimum)",
        # --- reference (single) ---
        "ref_info_title":  "Energy reference",
        "ref_info_body":   (
            "Indicate which points are the REACTANTS (asymptote).\n"
            "Options:  point | range | min"
        ),
        "ref_mode_title":  "Reference mode",
        "ref_mode_prompt": "  'point'  → single row\n  'range'  → average over row range\n  'min'    → minimum of the curve\n(point / range / min):",
        "row_ini":   "Start row",  "row_fin":   "End row",
        "row_ini_p": "Start row of range (1–{n}):",
        "row_fin_p": "End row of range (1–{n}):",
        "row_ref":   "Reference row",
        "row_ref_p": "Row for reactants (1–{n}):",
        # --- visual options ---
        "title_title":   "Title",     "title_prompt":  "Graph title:",
        "title_def":     "Graph",
        "xlabel_title":  "X axis",    "xlabel_prompt": "X axis label:",
        "xlabel_def":    "Reaction coordinate",
        "ylabel_title":  "Y axis",    "ylabel_prompt": "Y axis label:",
        "ylabel_def":    "Value",
        "color_title":         "Color",
        "color_prompt":        "Curve color (name or hex).\nENTER → default blue.",
        "curve_label_title":   "Curve label",
        "curve_label_prompt":  "Legend label for the curve.\n'no' / 'none' / blank → no legend entry.",
        "asym_v_title":        "Vertical asymptote",
        "asym_v_prompt":       "Vertical asymptote?\n  0       → none\n  X       → X axis value  (e.g. 2.5)",
        "asym_h_title":        "Horizontal asymptote",
        "asym_h_prompt":       "Horizontal asymptote?\n  0       → none\n  X       → Y axis value  (e.g. -10.3)",
        "asym_h_prompt_r":     "Horizontal asymptote?\n  0       → none\n  X       → Y axis value  (e.g. -10.3)\n  R       → at reactants  (E = 0)",
        "asym_label_title":    "Asymptote label",
        "asym_label_prompt":   "Legend label.\n'no' / 'none' / blank → no label.",
        "asym_color_title":    "Asymptote color",
        "asym_color_prompt":   "Color (name or hex).\nENTER → default red.",
        # --- annotations (single) ---
        "annot_title":   "Annotations R / TSi / P",
        "annot_auto":    "Auto-detect critical points? (y/n)",
        "annot_manual":  (
            "Enter the rows for R, TS1, TS2, … P separated by commas.\n"
            "Use 0 to skip R or P.\n"
            "Example: 1, 45, 90   →  R at row 1, TS1 at 45, P at 90\n"
            "Valid range: 1–{n}"
        ),
        "curve_label":   "Energy profile",
        "ref_label":     "Reactants (E = 0)",
        # --- multiple ---
        "multi_cols_title":  "Y columns",
        "multi_cols_prompt": (
            "Columns to plot as Y, separated by commas.\n"
            "  Absolute:  3,4,5,6\n"
            "  Relative:  3_rel,4,5_rel,6\n"
            "Valid range: 1–{n}"
        ),
        "multi_labels_title":  "Curve labels",
        "multi_labels_prompt": (
            "Labels for each curve separated by commas\n"
            "(leave blank to use 'Col N').\n"
            "Number of labels: {k}"
        ),
        # --- data filter ---
        "filter_title":  "Data filter",
        "filter_prompt": (
            "Rows to display (ranges separated by commas).\n"
            "  Examples:  1-50          → only rows 1 to 50\n"
            "             1-30, 60-100  → rows 1-30 and 60-100\n"
            "             25            → only row 25\n"
            "  'all' / ENTER            → show all rows\n"
            "Valid range: 1–{n}"
        ),
        # --- editing ---
        "invalid":       "Invalid value",
        "invalid_msg":   "Enter a number between {a} and {b}.",
        "no_data":       "No data",
        "no_data_msg":   "No numeric rows found in file.",
        "read_error":    "Read error",
        "edit_title":    "Edit graph",
        "edit_prompt_single": (
            "What would you like to modify? (ENTER to finish)\n\n"
            "  title       → change title\n"
            "  xlabel      → X axis label\n"
            "  ylabel      → Y axis label\n"
            "  label       → curve label in the legend\n"
            "  color       → curve color\n"
            "  asym        → redefine asymptotes\n"
            "  annot       → reposition R/TS/P labels\n"
            "  filter      → select data row range to display\n"
            "  save        → save image\n"
        ),
        "edit_prompt_multi": (
            "What would you like to modify? (ENTER to finish)\n\n"
            "  title     → change title\n"
            "  xlabel    → X axis label\n"
            "  ylabel    → Y axis label\n"
            "  asym      → redefine asymptotes\n"
            "  filter    → select data row range to display\n"
            "  save      → save image\n"
        ),
        "save_title":    "Save image",
        "save_prompt":   "File name (no extension):",
        "save_def":      "graph",
        "save_fmt":      "Format (png / pdf / svg):",
        "save_ok":       "Image saved as:\n{f}",
        "auto_found":    "Critical points detected automatically:\n{pts}\n\nAccept? (y/n)",
        "auto_none":     "No local maxima detected.\nOnly R and P (first and last points) will be used.",
        # --- flexible ---
        "flex_dim_title":       "Dimension",
        "flex_dim_prompt":      "2D or 3D?\n  2 → 2D plot\n  3 → 3D plot",
        "flex_3d_type_title":   "3D plot type",
        "flex_3d_type_prompt":  (
            "Type of 3D visualization:\n"
            "  scatter   → 3D point cloud\n"
            "  surface   → interpolated surface\n"
            "  contour   → heatmap / contour lines\n"
            "  mapa      → 2D scatter with Z encoded as point color"
        ),
        "flex_axis_title":      "Axis {ax}",
        "flex_axis_prompt":     (
            "Column or expression for axis {ax}.\n\n"
            "  Plain number:       2                    → column 2\n"
            "  Relative to min:    2_rel  or  col2_rel  → col2 − min(col2)\n"
            "  Two columns:        col2+col3\n"
            "  Many columns:       col6+col4-col5-col3\n"
            "  Mixed relative:     col2_rel+col3\n"
            "  With parentheses:   (col2+col3)/(col4-col5)\n"
            "  Function:           col1*np.sin(col2)\n\n"
            "Any combination of  +  -  *  /  **  and np.* functions is supported.\n"
            "Available columns: 1–{n}"
        ),
        "flex_n_curves_title":      "Number of Y curves",
        "flex_n_curves_prompt":     "How many Y curves do you want to plot? (minimum 1)",
        "flex_curve_label_title":   "Curve {i} label",
        "flex_curve_label_prompt":  "Label for curve {i} (legend):",
        "flex_expr_error":      "Invalid expression",
        "flex_expr_error_msg":  "Could not evaluate expression:\n{e}",
        "flex_colormap_title":  "Colormap",
        "flex_colormap_prompt": (
            "Colormap name (ENTER → viridis):\n"
            "Examples: viridis, plasma, coolwarm, jet, RdBu"
        ),
        "zlabel_title":         "Z axis",
        "zlabel_prompt":        "Z axis label:",
        "zlabel_def":           "Z",
        "edit_prompt_flex_2d": (
            "What would you like to modify? (ENTER to finish)\n\n"
            "  title     → change title\n"
            "  xlabel    → X axis label\n"
            "  ylabel    → Y axis label\n"
            "  asym      → redefine asymptotes\n"
            "  filter    → select data row range to display\n"
            "  save      → save image\n"
        ),
        "edit_prompt_flex_3d": (
            "What would you like to modify? (ENTER to finish)\n\n"
            "  title     → change title\n"
            "  xlabel    → X axis label\n"
            "  ylabel    → Y axis label\n"
            "  zlabel    → Z axis label\n"
            "  colormap  → change colormap\n"
            "  type      → change plot type (scatter / surface / contour / mapa)\n"
            "  asym      → redefine asymptotes\n"
            "  filter    → select data row range to display\n"
            "  save      → save image\n"
        ),
    },
}

# ---------------------------------------------------------------------------
# Utilidades compartidas
# ---------------------------------------------------------------------------

_SAFE_NS_BASE = {
    "sin": np.sin, "cos": np.cos, "tan": np.tan,
    "exp": np.exp, "log": np.log, "log10": np.log10,
    "sqrt": np.sqrt, "abs": np.abs, "pi": np.pi,
    "arcsin": np.arcsin, "arccos": np.arccos, "arctan": np.arctan,
    "arctan2": np.arctan2,
}


def parse_expr(expr_str, data, n_cols, t):
    """Evalúa una expresión de columnas y devuelve un array numpy.

    Formatos admitidos:
      "2"            → columna 2
      "2_rel"        → col2 − min(col2)
      "col2"         → columna 2
      "col2_rel"     → col2 − min(col2)
      "col2+col3"    → suma de columnas
      "col2_rel+col3"→ (col2−min(col2)) + col3
    """
    expr_str = expr_str.strip()

    # Entero puro: "2" → columna 2
    try:
        n = int(expr_str)
        if 1 <= n <= n_cols:
            return data[:, n - 1].copy()
        messagebox.showerror(t["invalid"], t["invalid_msg"].format(a=1, b=n_cols))
        return None
    except ValueError:
        pass

    # "N_rel" abreviado sin prefijo "col" → convertir a "colN_rel"
    expr_str = re.sub(r'(?<![a-zA-Z])(\d+)_rel\b', r'col\1_rel', expr_str)

    def replace_col_rel(m):
        n = int(m.group(1))
        if n < 1 or n > n_cols:
            raise ValueError(f"col{n} fuera de rango (1–{n_cols})")
        return f"(_d[:, {n - 1}] - _d[:, {n - 1}].min())"

    def replace_col(m):
        n = int(m.group(1))
        if n < 1 or n > n_cols:
            raise ValueError(f"col{n} fuera de rango (1–{n_cols})")
        return f"_d[:, {n - 1}]"

    try:
        # colN_rel debe procesarse ANTES que colN para evitar sustitución parcial
        py_expr = re.sub(r'\bcol(\d+)_rel\b', replace_col_rel, expr_str)
        py_expr = re.sub(r'\bcol(\d+)\b',     replace_col,     py_expr)
    except ValueError as e:
        messagebox.showerror(t["flex_expr_error"], t["flex_expr_error_msg"].format(e=e))
        return None

    ns = {"_d": data, "np": np}
    ns.update(_SAFE_NS_BASE)

    try:
        result = eval(py_expr, ns)  # noqa: S307 — expresión del propio usuario
        arr = np.asarray(result, dtype=float)
        if arr.shape != (data.shape[0],):
            raise ValueError("La expresión no produce un vector con una entrada por fila.")
        return arr
    except Exception as e:
        messagebox.showerror(t["flex_expr_error"], t["flex_expr_error_msg"].format(e=e))
        return None


def _col_names_line(col_names, n_cols):
    """Devuelve una línea 'Cols: 1:Nombre  2:Nombre  …' o cadena vacía."""
    if not col_names:
        return ""
    parts = "  ".join(f"{i+1}:{col_names[i]}" for i in range(min(len(col_names), n_cols)))
    return f"Cols: {parts}\n\n"


def ask_col_expr(title, prompt, data, n_cols, t, col_names=None):
    """Pregunta repetidamente hasta obtener una expresión de columna válida.

    Si col_names está disponible, antepone una línea resumen de columnas al prompt.
    """
    header = _col_names_line(col_names, n_cols)
    full_prompt = header + prompt
    while True:
        raw = simpledialog.askstring(title, full_prompt)
        if raw is None:
            return None
        result = parse_expr(raw, data, n_cols, t)
        if result is not None:
            return result


def ask_asymptotes(t, has_reactants=False):
    """Pregunta si el usuario quiere asíntotas vertical y/u horizontal.

    has_reactants: si True, la asíntota horizontal admite 'R' (= 0, posición de reactivos).
    Devuelve lista de dicts: [{'dir':'h'|'v', 'value':float, 'label':str, 'color':str}]
    """
    result = []

    # --- Asíntota vertical ---
    v_raw = simpledialog.askstring(t["asym_v_title"], t["asym_v_prompt"], initialvalue="0")
    if v_raw is not None:
        v_str = v_raw.strip().replace(",", ".")
        if v_str and v_str != "0":
            try:
                v_val = float(v_str)
                v_lbl = clean_label(
                    simpledialog.askstring(t["asym_label_title"], t["asym_label_prompt"]), "")
                v_col = simpledialog.askstring(
                    t["asym_color_title"], t["asym_color_prompt"],
                    initialvalue="#d62728") or "#d62728"
                result.append({'dir': 'v', 'value': v_val, 'label': v_lbl, 'color': v_col})
            except ValueError:
                pass

    # --- Asíntota horizontal ---
    h_prompt_key = "asym_h_prompt_r" if has_reactants else "asym_h_prompt"
    h_raw = simpledialog.askstring(t["asym_h_title"], t[h_prompt_key], initialvalue="0")
    if h_raw is not None:
        h_str = h_raw.strip()
        h_val = None
        if has_reactants and h_str.upper() == "R":
            h_val = 0.0
        elif h_str and h_str != "0":
            try:
                h_val = float(h_str.replace(",", "."))
            except ValueError:
                pass
        if h_val is not None:
            h_lbl = clean_label(
                simpledialog.askstring(t["asym_label_title"], t["asym_label_prompt"]), "")
            h_col = simpledialog.askstring(
                t["asym_color_title"], t["asym_color_prompt"],
                initialvalue="#d62728") or "#d62728"
            result.append({'dir': 'h', 'value': h_val, 'label': h_lbl, 'color': h_col})

    return result


def draw_asymptotes(ax, asymptotes):
    """Dibuja asíntotas en ax. Silencia el error en ejes 3D (axhline/axvline no disponibles)."""
    if not asymptotes:
        return
    try:
        ax.get_zlim()
        return  # eje 3D — no compatible con axhline/axvline
    except AttributeError:
        pass
    for a in asymptotes:
        lbl = a['label'] if a['label'] else "_nolegend_"
        kw = dict(color=a['color'], linewidth=1.3, linestyle='--', alpha=0.85, label=lbl)
        if a['dir'] == 'h':
            ax.axhline(a['value'], **kw)
        else:
            ax.axvline(a['value'], **kw)


def parse_row_ranges(raw, n_rows):
    """Convierte '1-50, 75, 80-100' en máscara booleana de longitud n_rows.

    Devuelve None si el input significa 'todas las filas'.
    """
    if raw is None:
        return None
    s = raw.strip().lower()
    if not s or s in ("all", "todos", "todo", "todas", "reset"):
        return None

    mask = np.zeros(n_rows, dtype=bool)
    for part in s.replace(";", ",").split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            pieces = part.split("-", 1)
            try:
                a, b = int(pieces[0].strip()), int(pieces[1].strip())
                a = max(1, a)
                b = min(n_rows, b)
                if a <= b:
                    mask[a - 1:b] = True
            except ValueError:
                pass
        else:
            try:
                n = int(part)
                if 1 <= n <= n_rows:
                    mask[n - 1] = True
            except ValueError:
                pass

    return mask if mask.any() else None


def ask_row_filter(t, n_rows):
    """Muestra el diálogo de filtro de filas.

    Devuelve la nueva máscara booleana, o None si el usuario canceló
    (en cuyo caso el módulo debe conservar la máscara actual).
    Una máscara de todos True equivale a 'sin filtro'.
    """
    raw = simpledialog.askstring(
        t["filter_title"],
        t["filter_prompt"].format(n=n_rows),
    )
    if raw is None:
        return None  # cancelado → conservar filtro actual
    mask = parse_row_ranges(raw, n_rows)
    if mask is None:
        return np.ones(n_rows, dtype=bool)  # "todos" → sin filtro
    return mask


def get_axes_limits(ax):
    """Devuelve un dict con los límites actuales de los ejes (2D o 3D)."""
    lims = {'x': ax.get_xlim(), 'y': ax.get_ylim()}
    try:
        lims['z'] = ax.get_zlim()
    except AttributeError:
        pass
    return lims


def restore_axes_limits(ax, lims):
    """Reaplica los límites guardados por get_axes_limits."""
    ax.set_xlim(lims['x'])
    ax.set_ylim(lims['y'])
    if 'z' in lims:
        try:
            ax.set_zlim(lims['z'])
        except AttributeError:
            pass


def ask_int(t, title, prompt, min_val, max_val):
    while True:
        val = simpledialog.askinteger(title, prompt)
        if val is None:
            return None
        if min_val <= val <= max_val:
            return val
        messagebox.showwarning(t["invalid"], t["invalid_msg"].format(a=min_val, b=max_val))


def yes(answer):
    a = (answer or "").strip().lower()
    return a in ("s", "si", "sí", "y", "yes")


_NO_LABEL = {"no", "none", "ninguno", "ninguna"}

def clean_label(raw, default=""):
    """Normaliza la entrada del usuario para cualquier etiqueta de texto.

    - None (diálogo cancelado)   → default
    - blanco / 'no' / 'none'     → '' (sin etiqueta)
    - cualquier otro texto       → valor recortado
    """
    if raw is None:
        return default
    stripped = raw.strip()
    if not stripped or stripped.lower() in _NO_LABEL:
        return ""
    return stripped


def parse_int_list(raw, min_val, max_val):
    """Convierte una cadena de enteros separados por comas en lista filtrada por rango."""
    result = []
    for p in raw.replace(";", ",").split(","):
        try:
            v = int(p.strip())
            if min_val <= v <= max_val:
                result.append(v)
        except ValueError:
            pass
    return result


def apply_base_style(ax):
    """Aplica la cuadrícula y estilo visual común a todos los módulos."""
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator, AutoMinorLocator
    try:
        plt.style.use('seaborn-v0_8-whitegrid')
    except Exception:
        pass
    plt.rcParams['axes.grid'] = True
    plt.rcParams['axes.grid.which'] = 'both'

    # Ticks automáticos: se adaptan al rango de datos sin generar miles de ticks
    ax.xaxis.set_major_locator(MaxNLocator(nbins=10, steps=[1, 2, 5, 10]))
    ax.xaxis.set_minor_locator(AutoMinorLocator(2))
    ax.tick_params(axis='x', which='minor', length=4, color='gray')

    ax.yaxis.set_major_locator(MaxNLocator(nbins=10, steps=[1, 2, 5, 10]))
    ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax.tick_params(axis='y', which='minor', length=4, color='gray')

    ax.grid(which='major', linestyle='--', linewidth=1.0, alpha=0.8)
    ax.grid(which='minor', linestyle='--', linewidth=0.6, alpha=0.6)


def finalize_axes(ax, titulo, xlabel, ylabel):
    ax.set_xlabel(xlabel, fontsize=16)
    ax.set_ylabel(ylabel, fontsize=16)
    ax.set_title(titulo, fontsize=18, fontweight='bold', pad=12)
    ax.tick_params(axis='both', which='major', labelsize=13)
    handles, labels = ax.get_legend_handles_labels()
    visible = [(h, l) for h, l in zip(handles, labels)
               if l and not l.startswith('_')]
    if visible:
        hs, ls = zip(*visible)
        ax.legend(hs, ls, frameon=True, framealpha=0.95, shadow=True,
                  fontsize=13, loc='best')


def save_figure(fig, t):
    fname = simpledialog.askstring(t["save_title"], t["save_prompt"],
                                   initialvalue=t["save_def"]) or t["save_def"]
    fmt   = simpledialog.askstring(t["save_title"], t["save_fmt"],
                                   initialvalue="png") or "png"
    full  = f"{fname}.{fmt.strip().lower()}"
    fig.savefig(full, dpi=200, bbox_inches='tight')
    messagebox.showinfo(t["save_title"], t["save_ok"].format(f=full))

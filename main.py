#!/usr/bin/env python3
"""
Punto de entrada: selecciona idioma, archivo y tipo de gráfica,
y delega en el módulo correspondiente.
"""

import os
import re
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from tkinter import Tk, filedialog, simpledialog, messagebox

from common import LANG

# ---------------------------------------------------------------------------
# Persistencia del idioma
# ---------------------------------------------------------------------------
_CFG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lang.cfg")


def _load_lang():
    try:
        with open(_CFG_FILE, 'r') as f:
            return f.read().strip()
    except Exception:
        return "es"


def _save_lang(lang):
    try:
        with open(_CFG_FILE, 'w') as f:
            f.write(lang)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Carga de datos
# ---------------------------------------------------------------------------

def is_numeric_row(line):
    s = line.strip()
    if not s:
        return False
    try:
        [float(v) for v in s.split()]
        return True
    except ValueError:
        return False


def extract_header(filename):
    """Devuelve lista de nombres de columna desde la última línea de cabecera antes de los datos.

    Ignora líneas vacías, comentarios (#!@) y separadores (solo guiones/iguales).
    """
    header_line = None
    try:
        with open(filename, 'r', encoding='utf-8', errors='replace') as f:
            for line in f:
                s = line.strip()
                if not s:
                    continue
                # Líneas separadoras (-----, =====, etc.)
                if re.match(r'^[-=*_#+! ]+$', s):
                    continue
                # Comentarios puros
                if s.startswith(('#', '!', '@')):
                    cleaned = s.lstrip('#!@ \t')
                    # Solo guardar si parece una cabecera, no un comentario largo
                    tokens = cleaned.split()
                    if tokens and not any(len(tok) > 20 for tok in tokens):
                        header_line = cleaned
                    continue
                if is_numeric_row(s):
                    break
                header_line = s
    except Exception:
        pass

    if not header_line:
        return None
    return header_line.split()


def load_data(filename, t):
    try:
        with open(filename, 'r', encoding='utf-8', errors='replace') as f:
            rows = [list(map(float, line.split())) for line in f if is_numeric_row(line)]
    except Exception as e:
        messagebox.showerror(t["read_error"], str(e))
        return None

    if not rows:
        messagebox.showerror(t["no_data"], t["no_data_msg"])
        return None

    min_cols = min(len(r) for r in rows)
    data = np.array([r[:min_cols] for r in rows])
    if data.ndim == 1:
        data = data.reshape(-1, 1)
    return data


def _format_load_info(short_name, data, col_names, t):
    """Construye el texto del diálogo de archivo cargado."""
    n_rows, n_cols = data.shape
    lines = [
        short_name,
        f"Filas: {n_rows}  |  Columnas: {n_cols}",
        "",
    ]

    # Cabecera detectada
    if col_names:
        header_str = "  ".join(
            f"{i+1}:{col_names[i]}" for i in range(min(len(col_names), n_cols))
        )
        lines.append(f"Columnas detectadas:\n  {header_str}")
    else:
        lines.append(t["col_info"].format(n=n_cols))

    # Vista previa de las primeras 3 filas
    lines.append("")
    lines.append("Vista previa (primeras filas):")
    for row_idx in range(min(3, n_rows)):
        vals = "  ".join(f"{data[row_idx, c]:.5g}" for c in range(n_cols))
        lines.append(f"  Fila {row_idx+1}: {vals}")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------

def main():
    root = Tk()
    root.withdraw()

    # --- 1. Idioma (recuerda la última elección) ---
    default_lang = _load_lang()
    lang_choice = simpledialog.askstring(
        "Language / Idioma",
        "Elige idioma / Choose language:\n  'es'  → Español\n  'en'  → English\n\n"
        f"(último usado / last used: {default_lang})",
        initialvalue=default_lang
    )
    lang_key = "en" if (lang_choice or "").strip().lower() == "en" else "es"
    _save_lang(lang_key)
    t = LANG[lang_key]

    # --- 2. Tipo de gráfica ---
    graph_raw = simpledialog.askstring(
        t["main_graph_title"],
        t["main_graph_prompt"],
        initialvalue="sencilla" if lang_key == "es" else "single"
    )
    if not graph_raw:
        messagebox.showwarning(t["cancel_title"], t["cancel_body"])
        return

    graph_type = graph_raw.strip().lower()
    is_flex   = graph_type in ("flexible", "flex", "f", "avanzado")
    is_multi  = graph_type in ("multiple", "multi", "m")

    # --- 3. Selección de archivo ---
    messagebox.showinfo(t["info_title"], t["info_body"])
    filename = filedialog.askopenfilename(
        title=t["info_title"],
        filetypes=[("Data files", "*.txt *.dat *.out"), ("All files", "*.*")]
    )
    if not filename:
        messagebox.showwarning(t["cancel_title"], t["cancel_body"])
        return

    # --- 4. Carga de datos ---
    data = load_data(filename, t)
    if data is None:
        return

    n_rows, n_cols = data.shape
    short_name = filename.replace("\\", "/").split("/")[-1]
    col_names = extract_header(filename)

    # Truncar col_names si hay más nombres que columnas
    if col_names and len(col_names) > n_cols:
        col_names = col_names[:n_cols]

    messagebox.showinfo(
        t["load_title"],
        _format_load_info(short_name, data, col_names, t)
    )

    # --- 5. Delegar en el módulo correcto ---
    if is_flex:
        from flex_plot import run as run_flex
        run_flex(data, t, lang_key, root, col_names)
    elif is_multi:
        from multi_plot import run as run_multi
        run_multi(data, t, lang_key, root, col_names)
    else:
        from energy_profile import run as run_single
        run_single(data, t, lang_key, root, col_names)


if __name__ == "__main__":
    main()

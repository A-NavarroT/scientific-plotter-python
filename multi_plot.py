#!/usr/bin/env python3
"""
Módulo de gráfica múltiple: varias columnas Y frente a una columna X
en la misma figura, con la misma estética que energy_profile.
"""

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from tkinter import simpledialog

from common import (ask_int, ask_col_expr, parse_expr, clean_label,
                    apply_base_style, finalize_axes, save_figure,
                    ask_asymptotes, draw_asymptotes,
                    ask_row_filter, get_axes_limits, restore_axes_limits,
                    _col_names_line)

# Paleta de colores por defecto para las curvas
_DEFAULT_COLORS = [
    "#1f77b4", "#d62728", "#2ca02c", "#ff7f0e",
    "#9467bd", "#8c564b", "#e377c2", "#17becf",
]


def build_figure(x, ys, labels, titulo, xlabel, ylabel, asymptotes=None):
    fig, ax = plt.subplots(figsize=(10, 6))
    apply_base_style(ax)

    for i, (y, lbl) in enumerate(zip(ys, labels)):
        color = _DEFAULT_COLORS[i % len(_DEFAULT_COLORS)]
        ax.plot(x, y, color=color, linewidth=2.5, marker='o', markersize=4,
                alpha=0.85, label=lbl)

    draw_asymptotes(ax, asymptotes)
    finalize_axes(ax, titulo, xlabel, ylabel)
    fig.tight_layout()
    return fig, ax


def run(data, t, lang_key, root, col_names=None):
    n_rows, n_cols = data.shape

    # --- Columna X ---
    x = ask_col_expr(t["col_x_title"], t["col_x_prompt"].format(n=n_cols),
                     data, n_cols, t, col_names)
    if x is None:
        return

    # --- Columnas Y ---
    header = _col_names_line(col_names, n_cols)
    raw_cols = simpledialog.askstring(
        t["multi_cols_title"],
        header + t["multi_cols_prompt"].format(n=n_cols),
        initialvalue=",".join(str(c) for c in range(1, n_cols + 1))
    )
    if not raw_cols:
        return

    col_specs = [p.strip() for p in raw_cols.replace(";", ",").split(",") if p.strip()]
    if not col_specs:
        return

    ys = []
    for spec in col_specs:
        arr = parse_expr(spec, data, n_cols, t)
        if arr is None:
            return
        ys.append(arr)

    # --- Etiquetas de las curvas ---
    raw_labels = simpledialog.askstring(
        t["multi_labels_title"],
        t["multi_labels_prompt"].format(k=len(ys)),
        initialvalue=",".join(col_specs)
    )
    if raw_labels and raw_labels.strip():
        lbl_parts = [p.strip() for p in raw_labels.split(",")]
        labels = [clean_label(lbl_parts[i] if i < len(lbl_parts) else col_specs[i],
                              col_specs[i])
                  for i in range(len(ys))]
    else:
        labels = list(col_specs)

    # --- Opciones visuales ---
    titulo = clean_label(simpledialog.askstring(t["title_title"], t["title_prompt"],
                                                initialvalue=t["title_def"]), t["title_def"])
    xlabel = clean_label(simpledialog.askstring(t["xlabel_title"], t["xlabel_prompt"],
                                                initialvalue=t["xlabel_def"]), t["xlabel_def"])
    ylabel = clean_label(simpledialog.askstring(t["ylabel_title"], t["ylabel_prompt"],
                                                initialvalue=t["ylabel_def"]), t["ylabel_def"])

    # --- Asíntotas ---
    asymptotes = ask_asymptotes(t, has_reactants=False)

    # --- Filtro de datos (inicialmente todas las filas) ---
    row_mask = np.ones(n_rows, dtype=bool)

    def _filtered_build():
        x_f  = x[row_mask]
        ys_f = [yi[row_mask] for yi in ys]
        return build_figure(x_f, ys_f, labels, titulo, xlabel, ylabel, asymptotes)

    # --- Dibujar (primera vez con datos completos para fijar límites de ejes) ---
    plt.ion()
    fig, ax = _filtered_build()
    plt.show()
    plt.pause(0.1)
    ref_lims = get_axes_limits(ax)

    # --- Bucle de edición ---
    edit_map = {
        "titulo": "titulo", "title": "titulo",
        "xlabel": "xlabel",
        "ylabel": "ylabel",
        "asintotas": "asintotas", "asym": "asintotas",
        "filtro":  "filtro", "filter": "filtro",
        "guardar": "guardar", "save": "guardar",
    }

    while True:
        root.update()
        action_raw = simpledialog.askstring(t["edit_title"], t["edit_prompt_multi"])
        if not action_raw:
            break
        action = edit_map.get(action_raw.strip().lower())

        if action == "titulo":
            titulo = clean_label(simpledialog.askstring(t["title_title"], t["title_prompt"],
                                                        initialvalue=titulo), titulo)
        elif action == "xlabel":
            xlabel = clean_label(simpledialog.askstring(t["xlabel_title"], t["xlabel_prompt"],
                                                        initialvalue=xlabel), xlabel)
        elif action == "ylabel":
            ylabel = clean_label(simpledialog.askstring(t["ylabel_title"], t["ylabel_prompt"],
                                                        initialvalue=ylabel), ylabel)
        elif action == "asintotas":
            asymptotes = ask_asymptotes(t, has_reactants=False)
        elif action == "filtro":
            new_mask = ask_row_filter(t, n_rows)
            if new_mask is not None:
                row_mask = new_mask
        elif action == "guardar":
            save_figure(fig, t)
            continue
        else:
            continue

        plt.close(fig)
        fig, ax = _filtered_build()
        restore_axes_limits(ax, ref_lims)
        plt.show()
        plt.pause(0.1)

    plt.ioff()
    plt.show()

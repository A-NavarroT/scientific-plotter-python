#!/usr/bin/env python3
"""
Módulo de gráfica sencilla: una sola curva con referencia energética,
detección de puntos críticos y bucle de edición.
"""

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from tkinter import simpledialog, messagebox
from scipy.signal import argrelmax, savgol_filter

from common import (ask_int, ask_col_expr, yes, clean_label,
                    apply_base_style, finalize_axes, save_figure,
                    ask_asymptotes, draw_asymptotes,
                    ask_row_filter, get_axes_limits, restore_axes_limits,
                    _col_names_line)


# ---------------------------------------------------------------------------
# Lógica específica de este módulo
# ---------------------------------------------------------------------------

def parse_annot_rows(raw, n_rows):
    result = []
    for p in raw.replace(";", ",").split(","):
        try:
            v = int(p.strip())
            result.append(v if 1 <= v <= n_rows else 0)
        except ValueError:
            pass
    return result


def auto_detect_critical(y, n_rows):
    w = max(5, n_rows // 6)
    if w % 2 == 0:
        w += 1
    w = min(w, n_rows if n_rows % 2 == 1 else n_rows - 1)
    y_smooth = savgol_filter(y, window_length=w, polyorder=3)
    order = max(3, w // 4)
    maxima = argrelmax(y_smooth, order=order)[0]
    return list(maxima)


def build_annotation_spec(annot_rows, n_rows):
    ts_colors = ["#d62728", "#ff7f0e", "#9467bd", "#8c564b", "#e377c2"]
    result = []
    if not annot_rows:
        return result
    n = len(annot_rows)
    for i, row in enumerate(annot_rows):
        if row == 0:
            continue
        if i == 0:
            lbl, lc = "R", "#2ca02c"
        elif i == n - 1:
            lbl, lc = "P", "#1f77b4"
        else:
            ts_idx = i - 1
            lbl = f"TS{ts_idx}" if (n - 2) > 1 else "TS"
            lc = ts_colors[(ts_idx - 1) % len(ts_colors)]
        result.append((row, lbl, lc))
    return result


def filter_annot_spec(annot_spec, row_mask):
    """Remapea los índices de anotación al array filtrado.

    Las filas que quedan fuera del filtro se descartan; las que están dentro
    se reindexan a su posición en el array filtrado.
    """
    if row_mask.all():
        return annot_spec
    cumsum = np.cumsum(row_mask)
    result = []
    for (row, lbl, lc) in annot_spec:
        if row_mask[row - 1]:
            new_row = int(cumsum[row - 1])
            result.append((new_row, lbl, lc))
    return result


def draw_annotations(ax, x, y, annot_spec):
    if not annot_spec:
        return
    y_range = np.ptp(y) if np.ptp(y) != 0 else 1.0
    dy_data = 0.07 * y_range
    for (row, lbl, lc) in annot_spec:
        xi = x[row - 1]
        yi = y[row - 1]
        ax.text(
            xi, yi + dy_data, lbl,
            ha='center', va='bottom',
            fontsize=14, fontweight='bold', color=lc,
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white',
                      edgecolor=lc, linewidth=1.8, alpha=0.92),
            clip_on=False,
        )
    y_tops = [y[row - 1] + dy_data for (row, _, __) in annot_spec]
    ylo, yhi = ax.get_ylim()
    new_top = max(yhi, max(y_tops) + 0.15 * y_range)
    ax.set_ylim(ylo, new_top)


def build_figure(x, y, color, titulo, xlabel, ylabel, annot_spec, t,
                 curve_label=None, asymptotes=None):
    fig, ax = plt.subplots(figsize=(10, 6))
    apply_base_style(ax)

    lbl = curve_label if curve_label is not None else t["curve_label"]
    ax.plot(x, y, color=color, linewidth=2.5, marker='o', markersize=4,
            alpha=0.85, label=lbl)

    draw_asymptotes(ax, asymptotes)
    draw_annotations(ax, x, y, annot_spec)
    finalize_axes(ax, titulo, xlabel, ylabel)
    fig.tight_layout()
    return fig, ax


# ---------------------------------------------------------------------------
# Punto de entrada llamado desde main.py
# ---------------------------------------------------------------------------

def run(data, t, lang_key, root, col_names=None):
    n_rows, n_cols = data.shape
    ref_modes_map = {"punto": "punto", "rango": "rango", "min": "min",
                     "point": "punto", "range": "rango"}

    # --- Columnas ---
    x = ask_col_expr(t["col_x_title"], t["col_x_prompt"].format(n=n_cols),
                     data, n_cols, t, col_names)
    if x is None: return
    y_raw = ask_col_expr(t["col_y_title"], t["col_y_prompt"].format(n=n_cols),
                         data, n_cols, t, col_names)
    if y_raw is None: return

    # --- Referencia ---
    messagebox.showinfo(t["ref_info_title"], t["ref_info_body"])
    ref_input = simpledialog.askstring(
        t["ref_mode_title"], t["ref_mode_prompt"],
        initialvalue="punto" if lang_key == "es" else "point"
    )
    if ref_input is None: return
    ref_mode = ref_modes_map.get(ref_input.strip().lower(), "punto")

    if ref_mode == "min":
        e_ref = np.min(y_raw)
    elif ref_mode == "rango":
        r0 = ask_int(t, t["row_ini"], t["row_ini_p"].format(n=n_rows), 1, n_rows)
        r1 = ask_int(t, t["row_fin"], t["row_fin_p"].format(n=n_rows), 1, n_rows)
        if r0 is None or r1 is None: return
        e_ref = np.mean(y_raw[min(r0, r1)-1 : max(r0, r1)])
    else:
        row_ref = ask_int(t, t["row_ref"], t["row_ref_p"].format(n=n_rows), 1, n_rows)
        if row_ref is None: return
        e_ref = y_raw[row_ref - 1]

    y = y_raw - e_ref

    # --- Opciones visuales ---
    titulo = clean_label(simpledialog.askstring(t["title_title"], t["title_prompt"],
                                                initialvalue=t["title_def"]), t["title_def"])
    xlabel = clean_label(simpledialog.askstring(t["xlabel_title"], t["xlabel_prompt"],
                                                initialvalue=t["xlabel_def"]), t["xlabel_def"])
    ylabel = clean_label(simpledialog.askstring(t["ylabel_title"], t["ylabel_prompt"],
                                                initialvalue=t["ylabel_def"]), t["ylabel_def"])
    color       = simpledialog.askstring(t["color_title"], t["color_prompt"],
                                         initialvalue="#1f77b4") or "#1f77b4"
    curve_label = clean_label(simpledialog.askstring(t["curve_label_title"],
                                                     t["curve_label_prompt"],
                                                     initialvalue=t["curve_label"]),
                              t["curve_label"])

    # --- Anotaciones ---
    def ask_annotations():
        auto_ans = simpledialog.askstring(t["annot_title"], t["annot_auto"],
                                          initialvalue="s" if lang_key == "es" else "y")
        if yes(auto_ans):
            maxima = auto_detect_critical(y, n_rows)
            if maxima:
                annot_rows_auto = [1] + [m + 1 for m in maxima] + [n_rows]
                pts_desc = ", ".join(
                    f"fila {r} (x={x[r-1]:.3g})" for r in annot_rows_auto
                )
                confirm = simpledialog.askstring(
                    t["annot_title"],
                    t["auto_found"].format(pts=pts_desc),
                    initialvalue="s" if lang_key == "es" else "y"
                )
                if yes(confirm):
                    return annot_rows_auto
            else:
                messagebox.showinfo(t["annot_title"], t["auto_none"])
                return [1, n_rows]
        raw = simpledialog.askstring(
            t["annot_title"],
            t["annot_manual"].format(n=n_rows),
            initialvalue=f"1, {n_rows}"
        )
        if not raw:
            return []
        return parse_annot_rows(raw, n_rows)

    annot_rows = ask_annotations()
    annot_spec = build_annotation_spec(annot_rows, n_rows)

    # --- Asíntotas ---
    asymptotes = ask_asymptotes(t, has_reactants=True)

    # --- Filtro de datos (inicialmente todas las filas) ---
    row_mask = np.ones(n_rows, dtype=bool)

    def _filtered_build():
        x_f = x[row_mask]
        y_f = y[row_mask]
        aspec_f = filter_annot_spec(annot_spec, row_mask)
        return build_figure(x_f, y_f, color, titulo, xlabel, ylabel, aspec_f, t,
                            curve_label, asymptotes)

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
        "etiqueta": "etiqueta", "label": "etiqueta",
        "color":    "color",
        "asintotas": "asintotas", "asym": "asintotas",
        "annot":   "annot",
        "filtro":  "filtro", "filter": "filtro",
        "guardar": "guardar", "save": "guardar",
    }

    while True:
        root.update()
        action_raw = simpledialog.askstring(t["edit_title"], t["edit_prompt_single"])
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
        elif action == "etiqueta":
            curve_label = clean_label(simpledialog.askstring(t["curve_label_title"],
                                                             t["curve_label_prompt"],
                                                             initialvalue=curve_label),
                                      curve_label)
        elif action == "color":
            color = simpledialog.askstring(t["color_title"], t["color_prompt"],
                                           initialvalue=color) or color
        elif action == "asintotas":
            asymptotes = ask_asymptotes(t, has_reactants=True)
        elif action == "annot":
            annot_rows = ask_annotations()
            annot_spec = build_annotation_spec(annot_rows, n_rows)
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

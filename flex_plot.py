#!/usr/bin/env python3
"""
Módulo flexible: gráficas 2D y 3D con operaciones entre columnas.
Soporta expresiones tipo col2+col3, col1*col2, etc.
"""

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401  (registra la proyección 3D)
from scipy.interpolate import griddata
from tkinter import simpledialog, messagebox

from common import (parse_expr, clean_label, apply_base_style, finalize_axes,
                    save_figure, ask_asymptotes, draw_asymptotes,
                    ask_row_filter, get_axes_limits, restore_axes_limits,
                    _col_names_line)

_DEFAULT_COLORS = [
    "#1f77b4", "#d62728", "#2ca02c", "#ff7f0e",
    "#9467bd", "#8c564b", "#e377c2", "#17becf",
]

_PLOT_TYPE_MAP = {
    "scatter":   "scatter",  "nube":       "scatter",
    "surface":   "surface",  "superficie": "surface",  "wireframe": "surface",
    "contour":   "contour",  "contorno":   "contour",  "heatmap":   "contour",
    "mapa":      "mapa",     "scatter2d":  "mapa",     "map":       "mapa",
}


def _ask_axis(ax_name, data, n_cols, t, col_names=None):
    """Pregunta repetidamente hasta obtener una expresión válida o cancelación."""
    header = _col_names_line(col_names, n_cols)
    prompt = header + t["flex_axis_prompt"].format(ax=ax_name, n=n_cols)
    while True:
        raw = simpledialog.askstring(
            t["flex_axis_title"].format(ax=ax_name),
            prompt,
        )
        if raw is None:
            return None
        result = parse_expr(raw, data, n_cols, t)
        if result is not None:
            return result


# ---------------------------------------------------------------------------
# Constructores de figuras
# ---------------------------------------------------------------------------

def _build_2d(x, ys, labels, titulo, xlabel, ylabel, asymptotes=None):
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


def _build_scatter3d(x, y, z, titulo, xlabel, ylabel, zlabel, cmap, asymptotes=None):
    fig = plt.figure(figsize=(10, 7))
    ax = fig.add_subplot(111, projection='3d')
    sc = ax.scatter(x, y, z, c=z, cmap=cmap, s=20, alpha=0.85)
    fig.colorbar(sc, ax=ax, shrink=0.5, pad=0.08, label=zlabel)
    ax.set_xlabel(xlabel, fontsize=14, labelpad=10)
    ax.set_ylabel(ylabel, fontsize=14, labelpad=10)
    ax.set_zlabel(zlabel, fontsize=14, labelpad=10)
    ax.set_title(titulo, fontsize=16, fontweight='bold', pad=14)
    ax.tick_params(axis='both', which='major', labelsize=11)
    draw_asymptotes(ax, asymptotes)
    fig.tight_layout()
    return fig, ax


def _build_surface(x, y, z, titulo, xlabel, ylabel, zlabel, cmap, t, asymptotes=None):
    xi = np.linspace(x.min(), x.max(), 120)
    yi = np.linspace(y.min(), y.max(), 120)
    Xi, Yi = np.meshgrid(xi, yi)
    try:
        Zi = griddata((x, y), z, (Xi, Yi), method='linear')
    except Exception as e:
        messagebox.showerror("Interpolación", str(e))
        return None, None

    fig = plt.figure(figsize=(10, 7))
    ax = fig.add_subplot(111, projection='3d')
    surf = ax.plot_surface(Xi, Yi, Zi, cmap=cmap, alpha=0.9,
                           linewidth=0, antialiased=True)
    fig.colorbar(surf, ax=ax, shrink=0.5, pad=0.08, label=zlabel)
    ax.set_xlabel(xlabel, fontsize=14, labelpad=10)
    ax.set_ylabel(ylabel, fontsize=14, labelpad=10)
    ax.set_zlabel(zlabel, fontsize=14, labelpad=10)
    ax.set_title(titulo, fontsize=16, fontweight='bold', pad=14)
    ax.tick_params(axis='both', which='major', labelsize=11)
    draw_asymptotes(ax, asymptotes)
    fig.tight_layout()
    return fig, ax


def _build_contour(x, y, z, titulo, xlabel, ylabel, zlabel, cmap, asymptotes=None):
    xi = np.linspace(x.min(), x.max(), 200)
    yi = np.linspace(y.min(), y.max(), 200)
    Xi, Yi = np.meshgrid(xi, yi)
    try:
        Zi = griddata((x, y), z, (Xi, Yi), method='linear')
    except Exception as e:
        messagebox.showerror("Interpolación", str(e))
        return None, None

    fig, ax = plt.subplots(figsize=(9, 7))
    try:
        plt.style.use('seaborn-v0_8-whitegrid')
    except Exception:
        pass

    pcm = ax.pcolormesh(Xi, Yi, Zi, cmap=cmap, shading='auto')
    contours = ax.contour(Xi, Yi, Zi, levels=10, colors='white',
                          linewidths=0.8, alpha=0.6)
    ax.clabel(contours, inline=True, fontsize=8, fmt='%.3g')
    fig.colorbar(pcm, ax=ax, label=zlabel)
    ax.set_xlabel(xlabel, fontsize=16)
    ax.set_ylabel(ylabel, fontsize=16)
    ax.set_title(titulo, fontsize=18, fontweight='bold', pad=12)
    ax.tick_params(axis='both', which='major', labelsize=13)
    draw_asymptotes(ax, asymptotes)
    fig.tight_layout()
    return fig, ax


def _build_scatter2d(x, y, z, titulo, xlabel, ylabel, zlabel, cmap, asymptotes=None):
    fig, ax = plt.subplots(figsize=(9, 7))
    apply_base_style(ax)
    ax.plot(x, y, color='dimgray', linewidth=1.2, alpha=0.6, zorder=1)
    sc = ax.scatter(x, y, c=z, cmap=cmap, s=40, alpha=0.90, zorder=2)
    cbar = fig.colorbar(sc, ax=ax)
    cbar.set_label(zlabel, fontsize=14)
    cbar.ax.tick_params(labelsize=11)
    ax.set_xlabel(xlabel, fontsize=16)
    ax.set_ylabel(ylabel, fontsize=16)
    ax.set_title(titulo, fontsize=18, fontweight='bold', pad=12)
    ax.tick_params(axis='both', which='major', labelsize=13)
    draw_asymptotes(ax, asymptotes)
    fig.tight_layout()
    return fig, ax


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------

def run(data, t, lang_key, root, col_names=None):
    n_rows, n_cols = data.shape

    # --- Dimensión ---
    dim_raw = simpledialog.askstring(
        t["flex_dim_title"], t["flex_dim_prompt"], initialvalue="2"
    )
    if not dim_raw:
        return
    is_3d = dim_raw.strip() == "3"

    # --- Tipo de plot 3D ---
    plot_type = "scatter"
    if is_3d:
        type_raw = simpledialog.askstring(
            t["flex_3d_type_title"], t["flex_3d_type_prompt"],
            initialvalue="scatter"
        )
        if type_raw is None:
            return
        plot_type = _PLOT_TYPE_MAP.get(type_raw.strip().lower(), "scatter")

    # --- Eje X ---
    x = _ask_axis("X", data, n_cols, t, col_names)
    if x is None:
        return

    # --- Curvas Y (solo 2D admite varias; 3D siempre una) ---
    ys, curve_labels = [], []
    if not is_3d:
        n_curves_raw = simpledialog.askstring(
            t["flex_n_curves_title"], t["flex_n_curves_prompt"], initialvalue="1"
        )
        if n_curves_raw is None:
            return
        try:
            n_curves = max(1, int(n_curves_raw.strip()))
        except ValueError:
            n_curves = 1

        for i in range(n_curves):
            ax_name = f"Y{i + 1}" if n_curves > 1 else "Y"
            yi = _ask_axis(ax_name, data, n_cols, t, col_names)
            if yi is None:
                return
            lbl_raw = simpledialog.askstring(
                t["flex_curve_label_title"],
                t["flex_curve_label_prompt"].format(i=i + 1),
                initialvalue=f"Y{i + 1}" if n_curves > 1 else "Y",
            )
            ys.append(yi)
            default_lbl = f"Y{i + 1}" if n_curves > 1 else "Y"
            curve_labels.append(clean_label(lbl_raw, default_lbl))
    else:
        yi = _ask_axis("Y", data, n_cols, t, col_names)
        if yi is None:
            return
        ys.append(yi)
        curve_labels.append("Y")

    z = None
    if is_3d:
        z = _ask_axis("Z", data, n_cols, t, col_names)
        if z is None:
            return

    # --- Opciones visuales ---
    titulo = clean_label(simpledialog.askstring(t["title_title"], t["title_prompt"],
                                                initialvalue=t["title_def"]), t["title_def"])
    xlabel = clean_label(simpledialog.askstring(t["xlabel_title"], t["xlabel_prompt"],
                                                initialvalue=t["xlabel_def"]), t["xlabel_def"])
    ylabel = clean_label(simpledialog.askstring(t["ylabel_title"], t["ylabel_prompt"],
                                                initialvalue=t["ylabel_def"]), t["ylabel_def"])
    zlabel = ""
    cmap = "viridis"
    if is_3d:
        zlabel = clean_label(simpledialog.askstring(t["zlabel_title"], t["zlabel_prompt"],
                                                    initialvalue=t["zlabel_def"]), t["zlabel_def"])
        cmap = simpledialog.askstring(
            t["flex_colormap_title"], t["flex_colormap_prompt"],
            initialvalue="viridis"
        ) or "viridis"

    # --- Asíntotas ---
    asymptotes = ask_asymptotes(t, has_reactants=False)

    # --- Filtro de datos (inicialmente todas las filas) ---
    row_mask = np.ones(n_rows, dtype=bool)

    # --- Función de dibujado (usa las variables del scope exterior por referencia) ---
    def build_fig():
        x_f  = x[row_mask]
        ys_f = [yi[row_mask] for yi in ys]
        z_f  = z[row_mask] if z is not None else None
        if not is_3d:
            return _build_2d(x_f, ys_f, curve_labels, titulo, xlabel, ylabel, asymptotes)
        elif plot_type == "scatter":
            return _build_scatter3d(x_f, ys_f[0], z_f, titulo, xlabel, ylabel, zlabel, cmap, asymptotes)
        elif plot_type == "surface":
            return _build_surface(x_f, ys_f[0], z_f, titulo, xlabel, ylabel, zlabel, cmap, t, asymptotes)
        elif plot_type == "mapa":
            return _build_scatter2d(x_f, ys_f[0], z_f, titulo, xlabel, ylabel, zlabel, cmap, asymptotes)
        else:
            return _build_contour(x_f, ys_f[0], z_f, titulo, xlabel, ylabel, zlabel, cmap, asymptotes)

    # --- Dibujar (primera vez con datos completos para fijar límites de ejes) ---
    plt.ion()
    fig, ax = build_fig()
    if fig is None:
        return
    plt.show()
    plt.pause(0.1)
    ref_lims = get_axes_limits(ax)

    # --- Bucle de edición ---
    edit_map = {
        "titulo": "titulo", "title": "titulo",
        "xlabel": "xlabel",
        "ylabel": "ylabel",
        "zlabel": "zlabel",
        "colormap": "colormap", "cmap": "colormap",
        "tipo": "tipo", "type": "tipo",
        "asintotas": "asintotas", "asym": "asintotas",
        "filtro": "filtro", "filter": "filtro",
        "guardar": "guardar", "save": "guardar",
    }

    while True:
        root.update()
        prompt = t["edit_prompt_flex_3d"] if is_3d else t["edit_prompt_flex_2d"]
        action_raw = simpledialog.askstring(t["edit_title"], prompt)
        if not action_raw:
            break
        action = edit_map.get(action_raw.strip().lower())

        redraw = True
        if action == "titulo":
            titulo = clean_label(simpledialog.askstring(t["title_title"], t["title_prompt"],
                                                        initialvalue=titulo), titulo)
        elif action == "xlabel":
            xlabel = clean_label(simpledialog.askstring(t["xlabel_title"], t["xlabel_prompt"],
                                                        initialvalue=xlabel), xlabel)
        elif action == "ylabel":
            ylabel = clean_label(simpledialog.askstring(t["ylabel_title"], t["ylabel_prompt"],
                                                        initialvalue=ylabel), ylabel)
        elif action == "zlabel" and is_3d:
            zlabel = clean_label(simpledialog.askstring(t["zlabel_title"], t["zlabel_prompt"],
                                                        initialvalue=zlabel), zlabel)
        elif action == "colormap" and is_3d:
            cmap = simpledialog.askstring(
                t["flex_colormap_title"], t["flex_colormap_prompt"],
                initialvalue=cmap
            ) or cmap
        elif action == "tipo" and is_3d:
            type_raw = simpledialog.askstring(
                t["flex_3d_type_title"], t["flex_3d_type_prompt"],
                initialvalue=plot_type
            )
            if type_raw:
                plot_type = _PLOT_TYPE_MAP.get(type_raw.strip().lower(), plot_type)
        elif action == "asintotas":
            asymptotes = ask_asymptotes(t, has_reactants=False)
        elif action == "filtro":
            new_mask = ask_row_filter(t, n_rows)
            if new_mask is not None:
                row_mask = new_mask
        elif action == "guardar":
            save_figure(fig, t)
            redraw = False
        else:
            redraw = False

        if redraw:
            plt.close(fig)
            fig, ax = build_fig()
            if fig is None:
                break
            restore_axes_limits(ax, ref_lims)
            plt.show()
            plt.pause(0.1)

    plt.ioff()
    plt.show()

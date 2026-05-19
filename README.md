# Scientific Data Plotter

A GUI-driven Python tool for generating publication-quality plots from columnar data files. Designed for computational chemistry workflows — reaction energy profiles, potential energy curves, geometry scans — but works with any whitespace-separated numerical data.

---

## What can it plot?

The tool covers three typical use cases in computational quantum chemistry:

**Reaction energy profiles** — zero the energy at a reference point (reactants), auto-detect transition states and label R / TS / P:

$$\Delta E = E(s) - E_{\text{ref}}$$

**Potential energy curves** — several methods/levels of theory on the same axes, with relative or absolute energy scales.

**Flexible 2D/3D plots** — any arithmetic combination of columns, including surfaces and contour maps:

$$Z = f(\text{col}_i, \text{col}_j) = \text{col}_2 + \text{col}_3 \;/\; \text{col}_4$$

---

## Features

- **Single-curve mode** (`s`): one Y column vs X, energy reference zeroing (point / range / minimum), automatic critical-point detection (local maxima → TS), R / TS / P labels
- **Multi-curve mode** (`m`): several Y columns on the same axes, automatic color cycling
- **Flexible mode** (`f`): arbitrary column expressions (`col2+col3`, `col1*np.sin(col2)`, …), 2D or 3D (scatter, interpolated surface, contour / heatmap, Z-as-color scatter)
- Automatic detection of column headers from the data file
- Interactive edit loop after every plot (title, axis labels, color, asymptotes, data range)
- Bilingual interface (Spanish / English) — language choice is remembered between runs
- Save to PNG, PDF, or SVG at 200 dpi

---

## Installation

Python 3.8+ and three standard scientific libraries:

```bash
pip install -r requirements.txt
```

---

## Usage

```bash
python main.py
```

A sequence of small dialogs guides you through the whole workflow — no command-line arguments needed.

### Typical workflow

1. Choose language (`es` / `en`) — remembered automatically on next run
2. Choose graph type: `s`, `m`, or `f`
3. Select the data file via a file-browser dialog
4. Confirm detected columns and data preview
5. Assign columns to axes (header names are shown in every dialog)
6. Set visual options (title, axis labels, color…)
7. Edit the live plot interactively, then save

### Graph types

| Type | Keywords | Description |
|------|----------|-------------|
| Single curve | `s`, `sencilla`, `single` | One Y vs X with energy-reference zeroing and critical-point annotations |
| Multiple curves | `m`, `multiple`, `multi` | Several Y columns on the same axes |
| Flexible | `f`, `flex`, `flexible` | Arbitrary expressions, 2D or 3D |

### Example — single-curve output

Load `example_proton_transfer.dat` (included), choose graph type `s`, column 1 for X and column 2 for Y:

```
File: example_proton_transfer.dat
Rows: 21  |  Columns: 4

Detected columns:
  1:RC(Ang)  2:E(kcal/mol)  3:d_AH(Ang)  4:d_HB(Ang)

Preview (first rows):
  Row 1: -4.0  -6.55  1.004  2.796
  Row 2: -3.6  -6.30  1.007  2.756
  Row 3: -3.2  -5.91  1.011  2.711
```

The tool zeros the energy at the reactant row, auto-detects the transition state, and annotates R / TS / P.

---

## File format

Any whitespace- or tab-separated file with numerical rows. Lines starting with `#`, `!`, or `@` are treated as comments and skipped. The first non-numeric, non-separator line is interpreted as a column header.

```
# opt203 reaction scan
 V-RC  ENERGY  D1(C-O)  D2(C-N)
------------------------------------------
 -8.9  -138898.709  3.40049  1.35896
 -8.7  -138898.970  3.34390  1.36050
 -8.5  -138899.276  3.29725  1.36014
 ...
```

---

## Column expressions (Flexible mode)

| Expression | Meaning |
|-----------|---------|
| `2` | Column 2 |
| `2_rel` or `col2_rel` | Column 2 − min(column 2) |
| `col2+col3` | Sum of columns 2 and 3 |
| `(col2+col3)/col4` | Arithmetic combination |
| `col6+col4-col5-col3` | Multiple columns |
| `col1*np.sin(col2)` | Any NumPy function |

Supported operators: `+`, `-`, `*`, `/`, `**`. All `np.*` functions are available.

---

## Interactive edit commands

After a plot is drawn, a dialog offers these commands:

| Command | Effect |
|---------|--------|
| `titulo` / `title` | Change the plot title |
| `xlabel` / `ylabel` | Change axis labels |
| `color` | Change curve color (name or hex) |
| `etiqueta` / `label` | Change legend label |
| `asintotas` / `asym` | Add / remove asymptotes |
| `annot` | Reposition R / TS / P labels |
| `filtro` / `filter` | Restrict the displayed row range |
| `guardar` / `save` | Save to file (PNG / PDF / SVG) |
| *(blank / Enter)* | Close the editor |

---

## Project structure

```
graph/
├── main.py                        # Entry point: language, graph type, file selection, header detection
├── common.py                      # Shared helpers: localised strings, column-expression parser, style utils
├── energy_profile.py              # Single-curve mode with critical-point annotations
├── multi_plot.py                  # Multi-curve mode
├── flex_plot.py                   # Flexible 2D/3D mode
└── example_proton_transfer.dat    # Synthetic example data (proton transfer profile)
```

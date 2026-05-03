# 📊 Compact Multidimensional Visualizer
### Mini Project — Stage I Documentation Index

---

## 🗂️ Documentation Files

| File | What It Covers |
|------|---------------|
| [`README.md`](./README.md) | This file — Project Overview & Setup Guide |
| [`ARCHITECTURE.md`](./ARCHITECTURE.md) | System Architecture, Data Flow, Component Map |
| [`CODE_EXPLANATION.md`](./CODE_EXPLANATION.md) | Full line-by-line Code Walkthrough |
| [`ALGORITHMS.md`](./ALGORITHMS.md) | Deep Dive: PCA, t-SNE, Heatmap, Radar, Parallel Coords |
| [`OUTPUT_WORKING.md`](./OUTPUT_WORKING.md) | Step-by-step Output Working & User Interaction Flow |

---

## 🔍 Project Summary

The **Compact Multidimensional Visualizer** is an interactive web dashboard built in Python that:
- Accepts any **CSV dataset** via drag-and-drop
- Applies **Dimensionality Reduction** (PCA or t-SNE) to high-dimensional data
- Renders **4 synchronized interactive charts** simultaneously:
  1. 2D / 3D Scatter Plot (after dimension reduction)
  2. Radar (Spider) Chart — hover-activated per data point
  3. Parallel Coordinates Plot — shows multi-feature data flow
  4. Correlation Heatmap — shows feature relationships

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Web Framework | **Dash** (by Plotly) | UI + Reactive callbacks |
| UI Styling | **Dash Bootstrap Components (dbc)** | Bootstrap-based layout |
| Data Layer | **Pandas** | CSV parsing, DataFrame operations |
| ML / Stats | **Scikit-Learn** | StandardScaler, PCA, t-SNE |
| Visualization | **Plotly Express + Graph Objects** | All interactive charts |
| Utilities | **NumPy, io, base64** | Array math, file decoding |

---

## ⚙️ Setup & Running

### Step 1 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Run the App
```bash
py app.py
```

### Step 3 — Open in Browser
```
http://127.0.0.1:8050/
```

### Step 4 — Test with a Dataset
Recommended free CSV datasets:
- **Iris** → https://archive.ics.uci.edu/ml/datasets/iris
- **Titanic** → from Kaggle
- **Wine Quality** → https://archive.ics.uci.edu/ml/datasets/wine+quality

---

## 📁 Project File Structure

```
Mini Project/
├── app.py                  ← Main Application (Entry Point)
├── generate_pptx.py        ← Presentation Generator Script
├── Presentation.pptx       ← Auto-generated PowerPoint
├── Presentation.html       ← Reveal.js HTML Presentation
├── Presentation_Script.md  ← Speaker Notes
├── requirements.txt        ← Python Dependencies
└── docs/
    ├── README.md           ← This file
    ├── ARCHITECTURE.md     ← System Architecture
    ├── CODE_EXPLANATION.md ← Full Code Walkthrough
    ├── ALGORITHMS.md       ← Algorithm Deep Dives
    └── OUTPUT_WORKING.md   ← App Output Behavior
```

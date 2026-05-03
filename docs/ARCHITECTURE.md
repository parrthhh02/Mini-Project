# 🏗️ System Architecture — Compact Multidimensional Visualizer

---

## 1. High-Level Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        USER BROWSER                         │
│                                                             │
│   ┌───────────┐     ┌──────────────────────────────────┐   │
│   │  SIDEBAR  │     │         MAIN CONTENT AREA         │   │
│   │  (Width:3)│     │          (Width: 9)               │   │
│   │           │     │  ┌─────────────┐ ┌─────────────┐ │   │
│   │ [Upload]  │     │  │ Scatter Plot│ │ Radar Chart │ │   │
│   │ [Target ▼]│     │  │  (PCA/tSNE) │ │  (on hover) │ │   │
│   │ [Feats  ▼]│     │  └─────────────┘ └─────────────┘ │   │
│   │ [Algo ●  ]│     │  ┌─────────────┐ ┌─────────────┐ │   │
│   │ [2D/3D ● ]│     │  │  Parallel   │ │  Heatmap    │ │   │
│   │ [Perplex-]│     │  │  Coords     │ │  (Corr Mx)  │ │   │
│   │ [ity     ]│     │  └─────────────┘ └─────────────┘ │   │
│   └───────────┘     └──────────────────────────────────┘   │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP (localhost:8050)
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                    DASH SERVER (Flask + Python)               │
│                                                              │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────────┐ │
│  │  CALLBACK 1  │   │  CALLBACK 2  │   │   CALLBACK 3     │ │
│  │  File Parser │   │  UI Toggle   │   │  Main Viz Engine │ │
│  │  (Upload →   │   │  (PCA→hide   │   │  (Data → 4 figs) │ │
│  │   Store +    │   │   tSNE→show  │   │                  │ │
│  │   Dropdowns) │   │   slider)    │   │  StandardScaler  │ │
│  └──────────────┘   └──────────────┘   │  → PCA / t-SNE   │ │
│                                        │  → Scatter       │ │
│  ┌──────────────┐                      │  → ParallelCoord │ │
│  │  CALLBACK 4  │                      │  → Heatmap       │ │
│  │  Radar Chart │                      └──────────────────┘ │
│  │  (on Hover   │                                           │
│  │   → row data │                                           │
│  │   → spider)  │                                           │
│  └──────────────┘                                           │
└──────────────────────────────────────────────────────────────┘
```

---

## 2. Data Flow Architecture

```
                        ┌──────────────┐
                        │  CSV File    │
                        │  (User PC)   │
                        └──────┬───────┘
                               │ Drag & Drop
                               ▼
                  ┌─────────────────────────┐
                  │  dcc.Upload Component   │
                  │  Encodes to Base64      │
                  └──────────┬──────────────┘
                             │ base64 string (contents)
                             ▼
                  ┌─────────────────────────┐
                  │   Callback 1            │
                  │   base64.b64decode()    │
                  │   pd.read_csv()         │
                  │   → df (DataFrame)      │
                  └──────────┬──────────────┘
                             │
              ┌──────────────┴──────────────┐
              │                             │
              ▼                             ▼
  ┌───────────────────────┐     ┌───────────────────────┐
  │   dcc.Store           │     │  Column Dropdowns UI  │
  │   (df.to_json)        │     │  Target + Features    │
  │   Browser Memory      │     │  (Dynamically built)  │
  └───────────┬───────────┘     └───────────────────────┘
              │ JSON string
              ▼
  ┌─────────────────────────────────────────────────────┐
  │                  Callback 3                         │
  │                                                     │
  │  pd.read_json() → DataFrame                         │
  │        │                                            │
  │        ▼                                            │
  │  StandardScaler → X_scaled (z-score normalized)     │
  │        │                                            │
  │        ▼                                            │
  │  ┌─────────────┐ or ┌─────────────────┐            │
  │  │  PCA Model  │    │  t-SNE Model    │            │
  │  │  n=2 or 3   │    │  n=2 or 3       │            │
  │  │  components │    │  + perplexity   │            │
  │  └──────┬──────┘    └────────┬────────┘            │
  │         └──────────┬─────────┘                     │
  │                    ▼                               │
  │           proj (projected coords)                  │
  │           shape: [n_samples × 2or3]                │
  │                    │                               │
  │       ┌────────────┴────────────┐                  │
  │       │                         │                  │
  │       ▼                         ▼                  │
  │  px.scatter/                  df[features].corr()  │
  │  scatter_3d                   → px.imshow          │
  │  → Scatter Fig                → Heatmap Fig        │
  │                                                    │
  │  px.parallel_coordinates()                         │
  │  → Parallel Fig                                    │
  └─────────────────────────────────────────────────────┘
              │
              ▼ (Hover event from Scatter Plot)
  ┌───────────────────────────────────┐
  │         Callback 4               │
  │  hoverData → pointNumber (index)  │
  │  df.iloc[index][features]         │
  │  → go.Scatterpolar (Radar)        │
  └───────────────────────────────────┘
```

---

## 3. Component Map

```
app.layout
│
├── html.Div (root)
│   ├── header  (dbc.NavbarSimple)
│   │   └── NavItem: "Project Stage-I"
│   │
│   └── dbc.Container (fluid)
│       └── dbc.Row
│           │
│           ├── dbc.Col (width=3) ← SIDEBAR
│           │   └── dbc.Card
│           │       ├── CardHeader: "Control Panel"
│           │       └── CardBody
│           │           ├── dcc.Upload (id='upload-data')
│           │           ├── html.Div (id='column-selection-area') ← DYNAMIC
│           │           ├── dbc.RadioItems (id='algo-selector') PCA/TSNE
│           │           ├── dbc.RadioItems (id='dim-selector') 2D/3D
│           │           └── html.Div (id='tsne-params')
│           │               └── dcc.Slider (id='perplexity-slider')
│           │
│           └── dbc.Col (width=9) ← MAIN CONTENT
│               └── dbc.Container (fluid)
│                   ├── dbc.Row
│                   │   ├── dcc.Graph (id='main-scatter-plot') lg=8
│                   │   └── dcc.Graph (id='radar-chart')       lg=4
│                   ├── dbc.Row
│                   │   ├── dcc.Graph (id='parallel-plot')     lg=7
│                   │   └── dcc.Graph (id='heatmap-plot')      lg=5
│                   └── html.Div (id='data-info-footer')
│
└── dcc.Store (id='stored-data') ← HIDDEN MEMORY
```

---

## 4. Callback Dependency Graph

```
[upload-data.contents] ──────────────────→ Callback 1
[upload-data.filename] ──────────────────→ Callback 1
                                              │
                                   ┌──────────┴──────────┐
                                   ▼                     ▼
                          [stored-data.data]    [column-selection-area]
                                   │                     │
              ┌────────────────────┤             ┌───────┴──────────┐
              │                    │             │                  │
              ▼                    ▼             ▼                  ▼
[algo-selector] ──→ Callback 2  [target-col]  [feature-cols]    (UI only)
                       │           │              │
                       ▼           └──────────────┼──────────────────┐
                [tsne-params]                     │                  │
                  .style                          ▼                  ▼
                                           Callback 3         Callback 4
[dim-selector] ────────────────────────→ Callback 3
[perplexity-slider] ───────────────────→ Callback 3
                                              │
                                   ┌──────────┴──────────────┐
                                   ▼           ▼             ▼
                            [scatter]    [parallel]     [heatmap]
                                   └── hover ──→ Callback 4
                                                     │
                                                     ▼
                                               [radar-chart]
```

---

## 5. State vs Input vs Output (Dash Concepts)

| Dash Concept | Meaning | Example in app.py |
|---|---|---|
| `Input(...)` | When this changes, re-run the callback | `Input('upload-data', 'contents')` |
| `State(...)` | Read this value, but don't trigger on change | `State('upload-data', 'filename')` |
| `Output(...)` | Write the return value here | `Output('stored-data', 'data')` |
| `dcc.Store` | Hidden client-side memory | Stores CSV as JSON between callbacks |

# 📝 Full Code Explanation — app.py (Line by Line)

---

## SECTION 1: Imports (Lines 1–12)

```python
import dash
from dash import dcc, html, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
import io
import base64
```

### What each import does:

| Import | Role |
|--------|------|
| `dash` | Core web framework. Manages the server (Flask underneath) and reactive state. |
| `dcc` (Dash Core Components) | Provides interactive widgets: `Graph`, `Upload`, `Dropdown`, `Slider`, `RadioItems`, `Store` |
| `html` | Wraps standard HTML elements: `html.Div`, `html.H5`, `html.P`, `html.Hr`, `html.Br`, `html.A` |
| `Input, Output, State` | Callback decorators — connect UI changes to Python logic |
| `callback_context` | (Imported but not directly used) — can identify which Input triggered a callback |
| `dbc` | Dash Bootstrap Components — grid system (Row/Col), NavBar, Card, Labels, etc. |
| `pd` (Pandas) | Reads CSV, holds data in DataFrame, column selection, correlation matrix |
| `np` (NumPy) | Numeric type checking (`np.number`) and array math |
| `px` (Plotly Express) | High-level chart API — 1 line to build scatter, heatmap, parallel_coordinates |
| `go` (Graph Objects) | Low-level chart API — needed for `Scatterpolar` (radar chart) and empty `Figure()` |
| `StandardScaler` | Z-score normalization: `(x - mean) / std` for each feature |
| `PCA` | Principal Component Analysis — linear dimensionality reduction |
| `TSNE` | t-Distributed Stochastic Neighbour Embedding — non-linear dim reduction |
| `io` | `io.StringIO` turns a string into a file-like object so `pd.read_csv()` / `pd.read_json()` can parse it |
| `base64` | Decodes the file contents uploaded via the browser (browser sends files as Base64 strings) |

---

## SECTION 2: App Initialization (Lines 14–16)

```python
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.LUX])
app.title = "Compact Multidimensional Visualizer"
```

### Explanation:
- `dash.Dash(__name__)` — Creates the Dash app. `__name__` helps Flask know the root path of the project.
- `external_stylesheets=[dbc.themes.LUX]` — Loads the **Bootstrap LUX** theme from a CDN. LUX is a clean, serif-heading theme that looks professional. Other options: DARKLY, CYBORG, FLATLY.
- `app.title` — Sets the text shown in the browser tab.

---

## SECTION 3: Header Component (Lines 20–29)

```python
header = dbc.NavbarSimple(
    brand="Multidimensional Data Visualization Dashboard",
    brand_href="#",
    color="primary",
    dark=True,
    children=[
        dbc.NavItem(dbc.NavLink("Project Stage-I (Mini Project)", active=True)),
    ],
    className="mb-4",
)
```

### Explanation:
- `dbc.NavbarSimple` → Bootstrap responsive top navigation bar.
- `brand` → The main title/text shown on the left of the navbar.
- `brand_href="#"` → Clicking the title scrolls to the top (no navigation away).
- `color="primary"` → Uses Bootstrap's primary color (blue by default in LUX).
- `dark=True` → Uses dark text contrast (white text on dark bg).
- `children` → A list of nav items added to the right side of the bar. `active=True` highlights the link.
- `className="mb-4"` → Bootstrap margin-bottom = 4 units (spacing below the navbar).

---

## SECTION 4: Sidebar Component (Lines 31–71)

```python
sidebar = dbc.Card([
    dbc.CardHeader(html.H5("Control Panel", className="text-center")),
    dbc.CardBody([
        html.P("1. Upload Dataset", className="fw-bold"),
        dcc.Upload(
            id='upload-data',
            children=html.Div(['Drag and Drop or ', html.A('Select CSV')]),
            style={
                'width': '100%', 'height': '60px', 'lineHeight': '60px',
                'borderWidth': '1px', 'borderStyle': 'dashed',
                'borderRadius': '5px', 'textAlign': 'center', 'marginBottom': '20px'
            },
            multiple=False
        ),
        html.Div(id='column-selection-area'),
        html.Hr(),
        html.P("2. Algorithm Settings", className="fw-bold"),
        dbc.Label("Choose Method:"),
        dbc.RadioItems(
            id="algo-selector",
            options=[{"label": "PCA", "value": "PCA"}, {"label": "t-SNE", "value": "TSNE"}],
            value="PCA",
            inline=True,
            className="mb-3",
        ),
        dbc.Label("Dimensions:"),
        dbc.RadioItems(
            id="dim-selector",
            options=[{"label": "2D", "value": "2D"}, {"label": "3D", "value": "3D"}],
            value="2D",
            inline=True,
            className="mb-3",
        ),
        html.Div(id='tsne-params', children=[
            dbc.Label("t-SNE Perplexity:"),
            dcc.Slider(id='perplexity-slider', min=5, max=50, step=1, value=30,
                       marks={5: '5', 50: '50'}),
        ], style={'display': 'none'}),
    ])
], className="h-100")
```

### Detailed Breakdown:

| Component | Purpose |
|-----------|---------|
| `dbc.Card` | A white-background container with rounded corners |
| `dbc.CardHeader` | Grey-tinted header section of the card |
| `dbc.CardBody` | The main content area of the card |
| `dcc.Upload` | Drag-and-drop / click-to-browse file uploader |
| `id='upload-data'` | Used by Callback 1 to listen for file uploads |
| `multiple=False` | Only allows one file at a time |
| `style={...}` | Inline CSS makes it look like a dashed upload box |
| `html.Div(id='column-selection-area')` | **Placeholder** — starts empty; Callback 1 fills it dynamically with dropdowns after upload |
| `dbc.RadioItems (algo-selector)` | Toggle between PCA and t-SNE. Default = PCA |
| `dbc.RadioItems (dim-selector)` | Toggle between 2D and 3D output. Default = 2D |
| `html.Div(id='tsne-params', style={'display':'none'})` | The perplexity slider is **hidden by default** and only shown when t-SNE is selected |
| `dcc.Slider (perplexity-slider)` | Range: 5–50, step 1, default 30. Controls t-SNE perplexity. |

---

## SECTION 5: Main Content Area (Lines 73–84)

```python
main_content = dbc.Container([
    dbc.Row([
        dbc.Col(dcc.Graph(id='main-scatter-plot'), lg=8, md=12),
        dbc.Col(dcc.Graph(id='radar-chart'), lg=4, md=12),
    ], className="mb-4"),
    dbc.Row([
        dbc.Col(dcc.Graph(id='parallel-plot'), lg=7, md=12),
        dbc.Col(dcc.Graph(id='heatmap-plot'), lg=5, md=12),
    ]),
    html.Hr(),
    html.Div(id='data-info-footer', className="text-muted text-center pb-4")
], fluid=True)
```

### Layout Logic (Bootstrap Grid):

```
Large Screen (lg ≥ 992px):
┌───────────────────────────┬────────────────┐
│  main-scatter-plot (8/12) │  radar-chart   │
│                           │    (4/12)      │
├────────────────────────────┬───────────────┤
│  parallel-plot (7/12)      │  heatmap-plot │
│                            │    (5/12)     │
└────────────────────────────┴───────────────┘

Mobile Screen (md = 12):
Each graph takes full width, stacks vertically.
```

- `dcc.Graph(id='...')` — Empty placeholders. These are filled by callbacks.
- `fluid=True` — Container uses full browser width (no Bootstrap max-width cap).
- `data-info-footer` — Shows summary text like "Dataset: 150 samples | Features: 4 | Algorithm: PCA".

---

## SECTION 6: App Layout Assembly (Lines 86–95)

```python
app.layout = html.Div([
    header,
    dbc.Container([
        dbc.Row([
            dbc.Col(sidebar, width=3),
            dbc.Col(main_content, width=9),
        ])
    ], fluid=True),
    dcc.Store(id='stored-data')
])
```

### Key Point — `dcc.Store`:
```
dcc.Store(id='stored-data')
```
- This is a **hidden, invisible component** that lives in the browser's memory.
- It stores the uploaded CSV as a **JSON string**.
- Multiple callbacks can read from it **without needing the user to re-upload** the file.
- It acts like a global variable, but safely scoped to the current browser session.

---

## SECTION 7: Callback 1 — File Upload Parser (Lines 100–124)

```python
@app.callback(
    [Output('stored-data', 'data'), Output('column-selection-area', 'children')],
    Input('upload-data', 'contents'),
    State('upload-data', 'filename')
)
def update_output(contents, filename):
    if contents is None: return None, ""
    
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    df = pd.read_csv(io.StringIO(decoded.decode('utf-8')))
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    
    selection_ui = [
        dbc.Label("Select Target (Coloring):"),
        dcc.Dropdown(id='target-col', options=[...], value=categorical_cols[0] if categorical_cols else None),
        html.Br(),
        dbc.Label("Select Features for Analysis:"),
        dcc.Dropdown(id='feature-cols', options=[...], value=numeric_cols[:4], multi=True),
    ]
    return df.to_json(date_format='iso', orient='split'), selection_ui
```

### Step-by-step logic:

1. **Guard Clause**: `if contents is None: return None, ""`
   - If no file uploaded yet, return empty/None to avoid crashing.

2. **Base64 Decode**:
   - The browser sends files as: `data:text/csv;base64,SGVsbG8,...`
   - `.split(',')` separates the metadata prefix from the actual data.
   - `base64.b64decode(content_string)` converts it back to raw bytes.
   - `.decode('utf-8')` turns bytes → string.

3. **CSV Parsing**:
   - `io.StringIO(decoded...)` creates a "virtual file" from the string.
   - `pd.read_csv()` parses it into a DataFrame.

4. **Column Classification**:
   - `select_dtypes(include=[np.number])` → columns with int/float values.
   - `select_dtypes(exclude=[np.number])` → columns with strings/categories.

5. **Dynamic UI Generation**:
   - Two `dcc.Dropdown` components are created in Python and returned as children.
   - `target-col` → For coloring the scatter plot (usually a category like species/class).
   - `feature-cols` → Multi-select for which numeric columns to use in ML.
   - `value=numeric_cols[:4]` → Auto-selects the first 4 features by default.

6. **Data Storage**:
   - `df.to_json(date_format='iso', orient='split')` → Converts DataFrame to a compact JSON string.
   - `orient='split'` stores columns and data separately (more compact format).

---

## SECTION 8: Callback 2 — t-SNE Slider Toggle (Lines 127–132)

```python
@app.callback(
    Output('tsne-params', 'style'),
    Input('algo-selector', 'value')
)
def toggle_tsne_settings(algo):
    return {'display': 'block'} if algo == 'TSNE' else {'display': 'none'}
```

### Logic:
- This is a **purely UI callback** — no data processing.
- Reads the currently selected algorithm.
- Returns CSS `display: block` (visible) if t-SNE, else `display: none` (hidden).
- This prevents the user from seeing a useless perplexity slider when they've selected PCA.

---

## SECTION 9: Callback 3 — Main Visualization Engine (Lines 135–183)

This is the most important function in the entire app.

```python
@app.callback(
    [Output('main-scatter-plot', 'figure'),
     Output('parallel-plot', 'figure'),
     Output('heatmap-plot', 'figure'),
     Output('data-info-footer', 'children')],
    [Input('stored-data', 'data'),
     Input('target-col', 'value'),
     Input('feature-cols', 'value'),
     Input('algo-selector', 'value'),
     Input('dim-selector', 'value'),
     Input('perplexity-slider', 'value')]
)
def update_graphs(json_data, target, features, algo, dims, perplexity):
```

### Step 1 — Data Reconstruction:
```python
df = pd.read_json(io.StringIO(json_data), orient='split')
X = df[features]
X_scaled = StandardScaler().fit_transform(X)
```
- Re-reads the JSON from `dcc.Store` back into a DataFrame.
- `X = df[features]` — selects only the user-chosen feature columns.
- `StandardScaler()` — normalizes each column to mean=0, std=1. **Critical** because PCA/t-SNE are distance-sensitive — a column with values in the thousands would dominate over one with values 0–1.

### Step 2 — Dimensionality Reduction:
```python
n_comp = 2 if dims == '2D' else 3

if algo == 'PCA':
    model = PCA(n_components=n_comp)
    proj = model.fit_transform(X_scaled)
else:
    p = min(perplexity, len(df)-1)
    model = TSNE(n_components=n_comp, perplexity=p, random_state=42)
    proj = model.fit_transform(X_scaled)
```
- `n_comp` is 2 or 3 depending on user's 2D/3D selection.
- `PCA.fit_transform(X_scaled)` → Computes principal components and projects data.
- `TSNE.fit_transform(X_scaled)` → Runs the t-SNE algorithm.
- `p = min(perplexity, len(df)-1)` → Safety check: perplexity must be less than sample count.
- `random_state=42` → Makes t-SNE deterministic/reproducible.
- Result: `proj` is a matrix of shape `[n_samples, 2 or 3]` — 2 or 3 new "coordinates" for every data point.

### Step 3 — Scatter Plot:
```python
if dims == '2D':
    fig_scatter = px.scatter(df, x=proj[:,0], y=proj[:,1], color=target, title="Scatter Plot")
else:
    fig_scatter = px.scatter_3d(df, x=proj[:,0], y=proj[:,1], z=proj[:,2], color=target, title="Scatter Plot")

fig_scatter.update_layout(margin=dict(l=0, r=0, b=0, t=40), uirevision='constant')
```
- `proj[:,0]` → First column of the reduced matrix (PC1 or tSNE-dim1).
- `color=target` → Colors points by the target column (e.g., Iris species).
- `uirevision='constant'` → Prevents the camera from resetting when data updates.

### Step 4 — Parallel Coordinates Plot:
```python
fig_parallel = px.parallel_coordinates(
    df,
    color=df[target].astype('category').cat.codes if target in df.columns else None,
    dimensions=features,
    title="Parallel Coordinates"
)
```
- Shows all features as parallel vertical axes.
- Lines connect each data point's values across all axes.
- `.astype('category').cat.codes` → Converts text categories (like "setosa") into integers (0, 1, 2) for coloring.

### Step 5 — Correlation Heatmap:
```python
corr = df[features].corr()
fig_heatmap = px.imshow(corr, text_auto=True, color_continuous_scale='RdBu_r', title="Heatmap")
```
- `df[features].corr()` → Computes Pearson correlation matrix (all feature pairs, values -1 to +1).
- `px.imshow()` → Visualizes it as a color grid.
- `color_continuous_scale='RdBu_r'` → Red = negative correlation, Blue = positive, White = none.
- `text_auto=True` → Prints correlation value inside each cell.

---

## SECTION 10: Callback 4 — Interactive Radar Chart (Lines 186–213)

```python
@app.callback(
    Output('radar-chart', 'figure'),
    [Input('main-scatter-plot', 'hoverData'),
     Input('stored-data', 'data'),
     Input('feature-cols', 'value')]
)
def update_radar(hoverData, json_data, features):
    if json_data is None or not features: return go.Figure()
    
    df = pd.read_json(io.StringIO(json_data), orient='split')
    
    index = hoverData['points'][0]['pointNumber'] if hoverData else 0
    row_values = df.iloc[index][features].values
    
    fig = go.Figure(data=go.Scatterpolar(
        r=row_values,
        theta=features,
        fill='toself',
        name=f'Sample {index}'
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True)),
        showlegend=False,
        title="Radar Chart",
        margin=dict(l=40, r=40, b=20, t=40)
    )
    return fig
```

### Key concepts:
- `hoverData` → A dict sent by Plotly when user hovers over a point. Contains: `{'points': [{'pointNumber': 42, 'x': ..., 'y': ...}]}`
- `hoverData['points'][0]['pointNumber']` → The row index of the hovered data point.
- `df.iloc[index][features].values` → Grabs the raw feature values of that specific row.
- `go.Scatterpolar` → A radar/spider chart. `r=values`, `theta=feature_names`, `fill='toself'` fills the polygon.
- Defaults to row 0 when no hover has happened yet.

---

## SECTION 11: Entry Point (Lines 215–216)

```python
if __name__ == '__main__':
    app.run(debug=True)
```

- `if __name__ == '__main__'` → Only runs the server if this file is directly executed (not imported).
- `app.run(debug=True)` → Starts the Flask development server with:
  - **Hot reload**: App restarts when you save `app.py`.
  - **Debug panel**: Shows Python errors directly in the browser.
  - Default URL: `http://127.0.0.1:8050/`

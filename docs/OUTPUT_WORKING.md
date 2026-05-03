# ▶️ Output Working — Full User Interaction Guide

This document describes exactly what happens in the app at every step — from server startup to every user action.

---

## PHASE 1: Server Startup

```bash
py app.py
```

### What happens internally:
```
1. Python executes app.py
2. All import statements run — libraries load into memory
3. Dash app object is created:
   app = dash.Dash(__name__, external_stylesheets=[dbc.themes.LUX])
4. All layout components are instantiated (header, sidebar, main_content)
5. app.layout is assembled — the full component tree is built
6. All 4 callbacks are registered with the Dash server
7. Flask development server starts on port 8050
8. Hot-reloader starts watching app.py for changes
```

### Console Output:
```
Dash is running on http://127.0.0.1:8050/

 * Serving Flask app 'app'
 * Debug mode: on
```

---

## PHASE 2: Initial Page Load (Browser opens http://127.0.0.1:8050/)

### What the user sees:
```
┌──────────────────────────────────────────────────────────────────┐
│ 🔵 Multidimensional Data Visualization Dashboard   Project...   │
├──────────────────────────────────────────────────────────────────┤
│ ┌─────────────────────┐  ┌────────────────────────────────────┐ │
│ │  Control Panel      │  │                                    │ │
│ │                     │  │    (empty graph area)              │ │
│ │ 1. Upload Dataset   │  │                                    │ │
│ │ ┌─────────────────┐ │  │                                    │ │
│ │ │ Drag and Drop   │ │  │                                    │ │
│ │ │ or Select CSV   │ │  │                                    │ │
│ │ └─────────────────┘ │  └────────────────────────────────────┘ │
│ │                     │                                         │
│ │ 2. Algorithm        │  Please upload a CSV file.              │
│ │ ● PCA  ○ t-SNE      │                                         │
│ │ ● 2D   ○ 3D         │                                         │
│ └─────────────────────┘                                         │
└──────────────────────────────────────────────────────────────────┘
```

### Internal state:
- `stored-data.data` = `None`
- `column-selection-area.children` = `""`
- All graphs show empty `go.Figure()`
- `data-info-footer` = `"Please upload a CSV file."`
- `tsne-params` is hidden (display: none)

---

## PHASE 3: CSV File Upload

### User action: Drag a CSV file into the upload box (e.g., iris.csv)

### What happens:
```
Browser Event:
  → File selected/dropped
  → Browser reads the file as binary
  → Encodes it to Base64 string
  → Sets dcc.Upload's 'contents' property

Dash detects 'contents' changed
  → Triggers Callback 1 (update_output)
```

### Inside Callback 1:
```python
# Input: contents = "data:text/csv;base64,c2VwYWxMZW5ndGgsc..."
# Input: filename = "iris.csv"

content_type, content_string = contents.split(',')
# content_type = "data:text/csv;base64"
# content_string = "c2VwYWxMZW5ndGgsc..."

decoded = base64.b64decode(content_string)
# decoded = b"sepalLength,sepalWidth,petalLength,..."

df = pd.read_csv(io.StringIO(decoded.decode('utf-8')))
# df = DataFrame with 150 rows × 5 columns

numeric_cols = ['SepalLengthCm', 'SepalWidthCm', 'PetalLengthCm', 'PetalWidthCm']
categorical_cols = ['Species']
```

### Output:
1. `stored-data.data` ← JSON string of the full DataFrame
2. `column-selection-area.children` ← Two new Dropdown components appear in sidebar

### What the user now sees (sidebar updates):
```
│ 1. Upload Dataset           │
│ ✅ iris.csv loaded          │
│                             │
│ Select Target (Coloring):   │
│ ┌────────────────────────┐  │
│ │ Species              ▾ │  │  ← auto-selected (first categorical)
│ └────────────────────────┘  │
│                             │
│ Select Features:            │
│ ┌────────────────────────┐  │
│ │ SepalLen × SepalWid ×  │  │  ← auto-selected (first 4 numeric)
│ │ PetalLen × PetalWid ×  │  │
│ └────────────────────────┘  │
```

---

## PHASE 4: First Graph Render

### Because `stored-data`, `target-col`, and `feature-cols` all changed, Callback 3 fires automatically.

### Inside Callback 3 (default: PCA, 2D):

```
X = df[['SepalLengthCm', 'SepalWidthCm', 'PetalLengthCm', 'PetalWidthCm']]
# Shape: 150 rows × 4 columns

X_scaled = StandardScaler().fit_transform(X)
# Each column: mean=0, std=1
# Shape: 150 × 4

model = PCA(n_components=2)
proj = model.fit_transform(X_scaled)
# Shape: 150 × 2
# proj[:,0] = PC1 scores (most important direction)
# proj[:,1] = PC2 scores (second most important direction)

fig_scatter = px.scatter(df, x=proj[:,0], y=proj[:,1], color='Species')
# 150 dots plotted, colored by species (setosa=blue, versicolor=orange, virginica=green)

fig_parallel = px.parallel_coordinates(df, color=..., dimensions=features)
# One vertical axis per feature, one line per row

corr = df[features].corr()
fig_heatmap = px.imshow(corr, ...)
# 4×4 color grid

footer = "Dataset: 150 samples | Features used: 4 | Algorithms applied: PCA"
```

### What the user now sees:

```
┌─────────────────────────────────────┬─────────────────┐
│  PCA Scatter Plot (2D)              │  Radar Chart    │
│                                     │  (empty/row 0)  │
│   ●●● setosa (blue)                 │    PetalLen     │
│      ●●●                            │       ↑         │
│           ●●● versicolor (orange)   │  ────●────      │
│                ●●●                  │       ↓         │
│                   ●●● virginica     │    PetalWid     │
│                      (green)        │                 │
└─────────────────────────────────────┴─────────────────┘
┌────────────────────────────┬────────────────────────────┐
│  Parallel Coordinates      │  Correlation Heatmap       │
│                            │  ┌──────────────────────┐  │
│  SepalLen SepalWid PetalLen│  │ 1.0 -0.1  0.8  0.8  │  │
│     │         │        │   │  │-0.1  1.0 -0.4 -0.4  │  │
│  ───────────────────────── │  │ 0.8 -0.4  1.0  1.0  │  │
│                            │  │ 0.8 -0.4  1.0  1.0  │  │
│                            │  └──────────────────────┘  │
└────────────────────────────┴────────────────────────────┘
Dataset: 150 samples | Features used: 4 | Algorithms applied: PCA
```

---

## PHASE 5: Hovering on the Scatter Plot (Radar Chart Updates)

### User action: Mouse moves over a dot in the scatter plot

### What happens:
```
Plotly detects hover event
→ Sets hoverData = {
    "points": [{
        "pointNumber": 42,
        "x": -2.3,
        "y": 0.7,
        ...
    }]
}
→ Callback 4 triggers
```

### Inside Callback 4:
```python
index = hoverData['points'][0]['pointNumber']  # = 42
row_values = df.iloc[42][features].values
# = [5.1, 2.5, 3.0, 1.1]  ← actual measurements of the 42nd iris

fig = go.Figure(data=go.Scatterpolar(
    r=[5.1, 2.5, 3.0, 1.1],
    theta=['SepalLengthCm', 'SepalWidthCm', 'PetalLengthCm', 'PetalWidthCm'],
    fill='toself'
))
```

### User sees:
The radar chart **instantly re-draws** as a polygon showing that specific flower's measurements. As you move the mouse across different dots, the radar chart **animates in real-time**.

---

## PHASE 6: Switching to t-SNE

### User action: Click "t-SNE" radio button

### Two callbacks fire simultaneously:

**Callback 2** (toggle slider):
```python
return {'display': 'block'}
# The perplexity slider appears in the sidebar
```

**Callback 3** (re-runs visualization):
```python
p = min(30, 150-1)  # = 30 (safe)
model = TSNE(n_components=2, perplexity=30, random_state=42)
proj = model.fit_transform(X_scaled)
# Result: different 2D layout, more cluster-focused
```

### What the user sees:
- The scatter plot **morphs** — clusters may appear more compact/separated vs PCA
- A "t-SNE Perplexity" slider appears below the algorithm selector
- The other 3 charts remain unchanged (they don't depend on algo choice)

> ⚠️ t-SNE is SLOWER than PCA. On 150 samples it's fast, but on 10,000+ rows it can take 30+ seconds.

---

## PHASE 7: Adjusting t-SNE Perplexity

### User action: Drag the perplexity slider from 30 → 5

**Callback 3 fires again:**
```python
p = min(5, 150-1)  # = 5
model = TSNE(n_components=2, perplexity=5, random_state=42)
proj = model.fit_transform(X_scaled)
```

### Effect:
- Low perplexity → points form many tiny tight clusters
- The scatter plot re-renders with the new layout

---

## PHASE 8: Switching to 3D

### User action: Click "3D" radio button

**Callback 3 fires:**
```python
n_comp = 3
model = PCA(n_components=3)
proj = model.fit_transform(X_scaled)
# Shape: 150 × 3

fig_scatter = px.scatter_3d(df, x=proj[:,0], y=proj[:,1], z=proj[:,2], color='Species')
```

### What the user sees:
```
The 2D flat scatter plot is replaced by a 3D interactive cube.
User can:
 - Click and drag to rotate the 3D view
 - Scroll to zoom in/out
 - Hover to see individual point details
 - The radar chart still updates on hover
```

---

## PHASE 9: Changing Feature Selection

### User action: Remove "SepalWidthCm" from features dropdown

**Callback 3 fires with updated `features` list:**
```python
features = ['SepalLengthCm', 'PetalLengthCm', 'PetalWidthCm']  # 3 features now
X = df[features]  # Shape: 150 × 3
X_scaled = StandardScaler().fit_transform(X)
# PCA now runs on 3 features instead of 4
```

### All charts update:
- Scatter plot re-runs PCA/t-SNE on only 3 features
- Parallel Coordinates drops the removed axis
- Heatmap shrinks to 3×3 grid
- Radar chart shows only 3 spokes

---

## PHASE 10: Changing Target Column

### User action: Change target dropdown from "Species" to "SepalLengthCm"

**Callback 3 fires with updated `target`:**
```python
color = df['SepalLengthCm']
# Instead of categorical (3 colors), now continuous (color gradient)

fig_parallel = px.parallel_coordinates(
    df,
    color=df['SepalLengthCm'].astype('category').cat.codes
)
```

### Effect:
- Scatter plot changes from 3 discrete colors (by species) → continuous gradient (by sepal length)
- Parallel coordinates lines change color accordingly

---

## Summary: What Each Graph Tells You

| Chart | What You Learn |
|-------|---------------|
| **PCA/t-SNE Scatter** | Are there natural groupings/clusters in the data? How separable are classes? |
| **Radar Chart** | What does an individual data point look like? Which features are high/low? |
| **Parallel Coordinates** | How do values flow across features? What are common patterns/trajectories? |
| **Correlation Heatmap** | Which features move together? Are any features redundant (high correlation)? |
| **Footer** | Quick metadata — sample count, feature count, algorithm used |

---

## Error Handling in the Code

| Scenario | How the Code Handles It |
|----------|------------------------|
| No file uploaded yet | `if contents is None: return None, ""` — returns empty/None safely |
| No features selected | `if json_data is None or not features: return go.Figure()` — returns blank charts |
| t-SNE perplexity ≥ sample count | `p = min(perplexity, len(df)-1)` — clamps value to safe range |
| No hover yet on scatter | `index = hoverData['points'][0]['pointNumber'] if hoverData else 0` — defaults to first row |
| target column doesn't exist | `if target in df.columns else None` — falls back to no color |

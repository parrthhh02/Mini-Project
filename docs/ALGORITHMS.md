# 🤖 Algorithm Deep Dive — PCA, t-SNE, and Visualization Methods

---

## 1. The Problem: "Curse of Dimensionality"

Humans can visualize data in at most **3 dimensions**. But real-world datasets have **tens or hundreds of columns (features)**. For example:
- Iris dataset → 4 features
- Titanic → 10+ features  
- Gene expression data → 20,000+ features

The question is: **How do we "see" this data?**

**Dimensionality Reduction** is the answer — mathematically compress many features into 2 or 3 while preserving the most important structure.

---

## 2. Data Preprocessing: StandardScaler

### Code:
```python
from sklearn.preprocessing import StandardScaler
X_scaled = StandardScaler().fit_transform(X)
```

### Why is this necessary?

Imagine a dataset with two columns:
```
Age (years): [25, 30, 45]       → range: 20–60
Salary (₹): [30000, 50000, 80000] → range: 30k–80k
```

Without scaling, PCA/t-SNE would think "Salary" is 1000x more important than "Age" just because its values are larger. This is wrong!

### What StandardScaler does:

For every feature column:
```
x_scaled = (x - mean(x)) / std(x)
```

After scaling:
- **mean = 0** for every column
- **standard deviation = 1** for every column

All features now contribute equally to the algorithm.

### Example:
```
Before scaling:        After scaling:
Age:    [25, 30, 45]  → [-1.07,  -0.27,  1.34]
Salary: [30k, 50k, 80k] → [-1.01, -0.07,  1.08]
```

---

## 3. PCA — Principal Component Analysis

### Code:
```python
from sklearn.decomposition import PCA
model = PCA(n_components=2)  # or 3
proj = model.fit_transform(X_scaled)
```

### What is PCA?

PCA is a **linear** dimensionality reduction technique. It finds new "directions" (called Principal Components) in the data that capture the **maximum variance**.

Think of it like this: imagine a cloud of data points in 3D space. PCA finds the best 2D "camera angle" that shows the most spread (variance) when you photograph it.

### Step-by-Step How PCA Works:

```
Step 1: Compute the Covariance Matrix
        Measures how much each feature pair varies together
        Shape: [n_features × n_features]

Step 2: Compute Eigenvectors and Eigenvalues
        Eigenvectors = the new "axes" / directions
        Eigenvalues  = how much variance each direction captures

Step 3: Sort Eigenvectors by Eigenvalue (largest first)
        PC1 = direction of maximum variance
        PC2 = direction of 2nd most variance (perpendicular to PC1)
        PC3 = direction of 3rd most variance

Step 4: Project Data
        proj = X_scaled × [PC1 | PC2]   (matrix multiplication)
        Result shape: [n_samples × 2]
```

### Visual Analogy:
```
Original 3D data:              After PCA → 2D:
    z                          
    │  ●                       PC2
    │ ●●●                       │  ●●
    │●●●●●●                     │●●●●
    └────── y                   │  ●●
   ╱                            └──────── PC1
  x                        
```

### Key Properties:
| Property | Value |
|----------|-------|
| Type | Linear transformation |
| Speed | Very fast (matrix operations) |
| Deterministic | Yes — same result every time |
| Preserves | Global structure / variance |
| n_components=2 | Returns 2 new axes (PC1, PC2) |
| n_components=3 | Returns 3 new axes (PC1, PC2, PC3) |

### Explained Variance:
- `model.explained_variance_ratio_` tells you what % of total data variance each PC captures.
- Example: `[0.72, 0.23]` → PC1 captures 72%, PC2 captures 23% → together 95% of data variance.

---

## 4. t-SNE — t-Distributed Stochastic Neighbor Embedding

### Code:
```python
from sklearn.manifold import TSNE
p = min(perplexity, len(df) - 1)
model = TSNE(n_components=2, perplexity=p, random_state=42)
proj = model.fit_transform(X_scaled)
```

### What is t-SNE?

t-SNE is a **non-linear** dimensionality reduction technique. Unlike PCA (which finds a best straight-line projection), t-SNE **rearranges** points in 2D/3D such that:
- Points that were **close together** in high-dimensional space → **stay close** in 2D.
- Points that were **far apart** → **stay far apart**.

This makes t-SNE extremely good at revealing **clusters** in data.

### Step-by-Step How t-SNE Works:

```
Step 1: Compute High-Dimensional Similarities
        For each pair (i, j), compute probability P(i,j):
        How likely would you pick point j as a neighbor of i?
        Uses Gaussian distribution centered at each point.
        
        P(i,j) is HIGH if points are nearby
        P(i,j) is LOW if points are far apart

Step 2: Initialize Random 2D Layout
        Place all points randomly in 2D space.

Step 3: Compute Low-Dimensional Similarities
        For the 2D positions, compute Q(i,j):
        Uses t-distribution (heavier tails than Gaussian).
        
        Why t-distribution? It gives more "breathing room"
        and prevents crowding in the center.

Step 4: Minimize KL Divergence (Gradient Descent)
        Objective: make Q(i,j) match P(i,j) as closely as possible
        
        KL Divergence = Σ P(i,j) × log(P(i,j) / Q(i,j))
        
        Iteratively move points to minimize this mismatch.

Step 5: Final Layout
        After convergence, nearby clusters appear well-separated.
```

### Perplexity Parameter:
```python
dcc.Slider(id='perplexity-slider', min=5, max=50, step=1, value=30)
```

Perplexity controls the **effective number of neighbors** each point considers:
- **Low perplexity (5–10)**: Focus on very local structure → tight, many small clusters.
- **High perplexity (30–50)**: Consider more global structure → fewer, larger clusters.
- **Rule of thumb**: Set between 5 and min(50, n_samples/5).

### Safety check in code:
```python
p = min(perplexity, len(df)-1)
```
t-SNE crashes if perplexity ≥ number of data points. This line prevents that.

### PCA vs t-SNE Comparison:

| Property | PCA | t-SNE |
|----------|-----|-------|
| Type | Linear | Non-linear |
| Speed | Very Fast | Slow (iterative) |
| Deterministic | Yes | No (unless `random_state` set) |
| Preserves | Global variance | Local neighborhood structure |
| Best for | Feature engineering, overview | Cluster visualization |
| Works on new data | Yes (transform) | No (must refit) |
| Axes meaningful | Yes (PC1, PC2) | No (arbitrary layout) |
| Handles large data | Yes | No (> 10k slow) |

---

## 5. Parallel Coordinates Plot

### Code:
```python
fig_parallel = px.parallel_coordinates(
    df,
    color=df[target].astype('category').cat.codes if target in df.columns else None,
    dimensions=features,
    title="Parallel Coordinates"
)
```

### What is it?

A Parallel Coordinates plot shows **multiple dimensions simultaneously** by drawing **vertical axes** side by side, one per feature. Each data point is drawn as a **continuous line** that passes through its value on each axis.

```
SepalLen  SepalWid  PetalLen  PetalWid
   │         │         │         │
   │─────────┼─────────┼─────────│  ← setosa (blue)
   │         │         │         │
   │         │         │─────────│  ← virginica (red)
   │         │─────────┼─────────│
```

### What can you read from it?
- **Parallel lines** between two axes → those features are **correlated**.
- **Crossing lines** between two axes → those features are **negatively correlated**.
- **Tight bundle** of lines for a group → those points form a **cluster**.

### Color encoding:
```python
df[target].astype('category').cat.codes
```
- Converts text like `["setosa", "virginica", "versicolor"]` → `[0, 2, 1]`
- These integer codes are used to assign colors along a color scale.

---

## 6. Correlation Heatmap

### Code:
```python
corr = df[features].corr()
fig_heatmap = px.imshow(corr, text_auto=True, color_continuous_scale='RdBu_r', title="Heatmap")
```

### What is it?

A heatmap visualizing the **Pearson Correlation Matrix** between all selected features.

### Pearson Correlation Coefficient (r):
```
r = Cov(X, Y) / (std(X) × std(Y))
```
- `r = +1.0` → Perfect positive correlation (as X increases, Y increases)
- `r = 0.0` → No correlation
- `r = -1.0` → Perfect negative correlation (as X increases, Y decreases)

### How to read the output:
```
          SepalLen  SepalWid  PetalLen  PetalWid
SepalLen  [  1.00  ] [-0.12] [  0.87] [  0.82]
SepalWid  [-0.12   ] [ 1.00] [-0.43 ] [-0.37 ]
PetalLen  [  0.87  ] [-0.43] [  1.00] [  0.96]
PetalWid  [  0.82  ] [-0.37] [  0.96] [  1.00]
```
- Diagonal is always 1.0 (every feature is perfectly correlated with itself).
- PetalLen & PetalWid → `0.96` = very highly correlated (grow together).
- SepalWid & PetalLen → `-0.43` = moderate negative correlation.

### Color Scale `RdBu_r`:
- 🔵 **Blue** → Strong positive correlation (+1.0)
- ⬜ **White** → No correlation (0.0)
- 🔴 **Red** → Strong negative correlation (-1.0)

---

## 7. Radar (Spider) Chart

### Code:
```python
fig = go.Figure(data=go.Scatterpolar(
    r=row_values,
    theta=features,
    fill='toself',
    name=f'Sample {index}'
))
```

### What is it?

A Radar chart displays **one data point's values across multiple features** as a polygon on a circular axis. Each spoke of the wheel represents one feature.

```
           PetalLen
              ↑
              │
SepalWid ─────●───── SepalLen
              │
              ↓
           PetalWid
```

- The **area** of the polygon indicates the overall magnitude of values.
- The **shape** shows which features are high vs low for that specific point.
- Each hover on the scatter plot updates this chart instantly.

### How it's triggered:
```python
Input('main-scatter-plot', 'hoverData')
```
- `hoverData` is automatically populated by Plotly whenever the user moves their mouse over the scatter plot.
- The callback extracts the `pointNumber` (the row index) and fetches that row from the DataFrame.

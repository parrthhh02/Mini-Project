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

# Initialize the Dash app with a professional Bootstrap theme
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.LUX])
app.title = "Compact Multidimensional Visualizer"

# --- UI Layout Components ---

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
        html.Div(id='column-selection-area'), # Populated after upload
        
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

app.layout = html.Div([
    header,
    dbc.Container([
        dbc.Row([
            dbc.Col(sidebar, width=3),
            dbc.Col(main_content, width=9),
        ])
    ], fluid=True),
    dcc.Store(id='stored-data') # Stores the dataframe as JSON
])

# --- Callbacks ---

# 1. Parse Uploaded File and Show Column Selectors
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
        dcc.Dropdown(id='target-col', options=[{'label': i, 'value': i} for i in categorical_cols + numeric_cols], 
                     value=categorical_cols[0] if categorical_cols else None),
        html.Br(),
        dbc.Label("Select Features for Analysis:"),
        dcc.Dropdown(id='feature-cols', options=[{'label': i, 'value': i} for i in numeric_cols], 
                     value=numeric_cols[:4], multi=True),
    ]
    return df.to_json(date_format='iso', orient='split'), selection_ui

# 2. Show/Hide t-SNE Parameters
@app.callback(
    Output('tsne-params', 'style'),
    Input('algo-selector', 'value')
)
def toggle_tsne_settings(algo):
    return {'display': 'block'} if algo == 'TSNE' else {'display': 'none'}

# 3. Main Visualization Engine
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
    if json_data is None or not features: return go.Figure(), go.Figure(), go.Figure(), "Please upload a CSV file."
    
    df = pd.read_json(io.StringIO(json_data), orient='split')
    X = df[features]
    X_scaled = StandardScaler().fit_transform(X)
    
    # Dimensionality Reduction
    n_comp = 2 if dims == '2D' else 3
    if algo == 'PCA':
        model = PCA(n_components=n_comp)
        proj = model.fit_transform(X_scaled)
    else:
        # Use a small perplexity if data is tiny
        p = min(perplexity, len(df)-1)
        model = TSNE(n_components=n_comp, perplexity=p, random_state=42)
        proj = model.fit_transform(X_scaled)
    
    # Scatter Plot
    if dims == '2D':
        fig_scatter = px.scatter(df, x=proj[:,0], y=proj[:,1], color=target, title="Scatter Plot")
    else:
        fig_scatter = px.scatter_3d(df, x=proj[:,0], y=proj[:,1], z=proj[:,2], color=target, title="Scatter Plot")
    
    fig_scatter.update_layout(margin=dict(l=0, r=0, b=0, t=40), uirevision='constant')

    # Parallel Coordinates
    fig_parallel = px.parallel_coordinates(df, color=df[target].astype('category').cat.codes if target in df.columns else None,
                                          dimensions=features, title="Parallel Coordinates")
    
    # Heatmap
    corr = df[features].corr()
    fig_heatmap = px.imshow(corr, text_auto=True, color_continuous_scale='RdBu_r', title="Heatmap")

    footer_text = f"Dataset: {len(df)} samples | Features used: {len(features)} | Algorithms applied: {algo}"
    
    return fig_scatter, fig_parallel, fig_heatmap, footer_text

# 4. Interactive Radar Chart (Updates on Hover)
@app.callback(
    Output('radar-chart', 'figure'),
    [Input('main-scatter-plot', 'hoverData'),
     Input('stored-data', 'data'),
     Input('feature-cols', 'value')]
)
def update_radar(hoverData, json_data, features):
    if json_data is None or not features: return go.Figure()
    
    df = pd.read_json(io.StringIO(json_data), orient='split')
    
    # Default to the first row if no hover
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

if __name__ == '__main__':
    app.run(debug=True)
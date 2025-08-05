from dash import html, dcc

def serve_layout(worker_ids):
    return html.Div([
        html.H2("Live FTIO Predictor Dashboard"),
        dcc.Dropdown(
            id="worker-dropdown",
            options=[{"label": f"Worker {w}", "value": w} for w in sorted(worker_ids)],
            multi=True,
            value=sorted(worker_ids),
        ),
        dcc.Graph(id="cosine-graph"),
        dcc.Interval(id="interval", interval=2000, n_intervals=0)
    ])

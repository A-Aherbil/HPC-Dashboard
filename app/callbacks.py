"""from dash import Input, Output
import numpy as np
import plotly.graph_objs as go


def build_evolving_wave(worker_segments, sample_rate=1000):
    t_all = []
    y_all = []

    # Sort and remove overlaps
    segments = sorted(worker_segments, key=lambda x: x["start"])
    cleaned_segments = []
    last_end = -1
    for seg in segments:
        if seg["start"] >= last_end:
            cleaned_segments.append(seg)
            last_end = seg["end"]

    for seg in cleaned_segments:
        start, end, freq = seg["start"], seg["end"], seg["freq"]
        duration = end - start
        if duration <= 0:
            continue

        t_segment = np.linspace(start, end, int(sample_rate * duration), endpoint=False)
        t_all.extend(t_segment)

    t_all = np.array(t_all)
    if len(t_all) < 2:
        return [], []

    f_interp = np.zeros_like(t_all)
    for seg in cleaned_segments:
        mask = (t_all >= seg["start"]) & (t_all < seg["end"])
        f_interp[mask] = seg["freq"]

    dt = np.mean(np.diff(t_all))
    phase = 2 * np.pi * np.cumsum(f_interp) * dt
    y_all = np.cos(phase)

    return t_all.tolist(), y_all.tolist()


def register_callbacks(app, ds=None):
    @app.callback(
        Output("cosine-graph", "figure"),
        Input("interval", "n_intervals"),
        Input("worker-dropdown", "value"),
    )
    def update_graph(n, selected_workers):
        # Simulated TEST data for Workers 0–3
        data = {
            0: [
                {"start": 0, "end": 2, "freq": 1},
                {"start": 2, "end": 4, "freq": 4},
                {"start": 4, "end": 6, "freq": 2},
            ],
            1: [
                {"start": 1, "end": 3, "freq": 2},
                {"start": 3, "end": 5, "freq": 3},
                {"start": 5, "end": 6, "freq": 1},
            ],
            2: [
                {"start": 0, "end": 1.5, "freq": 3},
                {"start": 1.5, "end": 3, "freq": 6},
            ],
            3: [
                {"start": 0, "end": 2, "freq": 0.5},
                {"start": 2, "end": 5, "freq": 5},
            ],
        }

        change_points = {
            0: [2.0, 4.0],
            1: [3.0, 5.0],
            2: [1.5],
            3: [2.0],
        }

        fig = go.Figure()
        colors = ['blue', 'green', 'orange', 'purple', 'pink', 'cyan']

        for worker in selected_workers:
            segments = data.get(worker, [])
            if segments:
                t_vals, y_vals = build_evolving_wave(segments)
                fig.add_trace(go.Scatter(
                    x=t_vals,
                    y=y_vals,
                    mode="lines",
                    name=f"Worker {worker}",
                    line=dict(color=colors[worker % len(colors)])
                ))

            for cp in change_points.get(worker, []):
                fig.add_trace(go.Scatter(
                    x=[cp, cp],
                    y=[-1.2, 1.2],
                    mode="lines",
                    name=f"W{worker} CP @ {cp:.2f}s",
                    line=dict(color="red", dash="dash")
                ))

        fig.update_layout(
            title="Cosine Waves with Frequency Changes and Change Points",
            xaxis_title="Time (s)",
            yaxis_title="Amplitude",
            showlegend=True
        )
        return fig
"""

from dash import Input, Output
import numpy as np
import plotly.graph_objs as go


def build_evolving_wave(worker_segments, sample_rate=1000):
    if not worker_segments:
        return [], []

    # Sort segments by start time
    segments = sorted(worker_segments, key=lambda x: x["start"])
    start_time = min(seg["start"] for seg in segments)
    end_time = max(seg["end"] for seg in segments)
    duration = end_time - start_time

    if duration <= 0:
        return [], []

    t_all = np.linspace(start_time, end_time, int(sample_rate * duration), endpoint=False)
    f_all = np.zeros_like(t_all)

    # Apply each frequency segment in order, overriding previous ones
    for seg in segments:
        mask = (t_all >= seg["start"]) & (t_all < seg["end"])
        f_all[mask] = seg["freq"]

    # Fill remaining zeros with last known frequency (to continue waveform)
    last_freq = segments[0]["freq"]
    for i in range(len(f_all)):
        if f_all[i] == 0:
            f_all[i] = last_freq
        else:
            last_freq = f_all[i]

    dt = np.mean(np.diff(t_all))
    phase = 2 * np.pi * np.cumsum(f_all) * dt
    y_all = np.cos(phase)

    return t_all.tolist(), y_all.tolist()



def register_callbacks(app, ds):
    @app.callback(
        Output("cosine-graph", "figure"),
        Input("interval", "n_intervals"),
        Input("worker-dropdown", "value"),
    )
    def update_graph(n, selected_workers):
        data, change_points = ds.get_all_data()
        fig = go.Figure()
        colors = ['blue', 'green', 'orange', 'purple', 'pink', 'cyan']

        for worker in selected_workers:
            segments = data.get(worker, [])
            if segments:
                t_vals, y_vals = build_evolving_wave(segments)
                fig.add_trace(go.Scatter(
                    x=t_vals,
                    y=y_vals,
                    mode="lines",
                    name=f"Worker {worker}",
                    line=dict(color=colors[worker % len(colors)])
                ))

            # Add change points as vertical dashed lines
            for cp in change_points.get(worker, []):
                fig.add_trace(go.Scatter(
                    x=[cp, cp],
                    y=[-1.2, 1.2],
                    mode="lines",
                    name=f"W{worker} CP @ {cp:.2f}s",
                    line=dict(color="red", dash="dash")
                ))

        fig.update_layout(
            title="Live Cosine Waves with Frequency Shifts and Change Points",
            xaxis_title="Time (s)",
            yaxis_title="Amplitude",
            showlegend=True
        )
        print(f"Worker {worker} segments:", segments)
        return fig

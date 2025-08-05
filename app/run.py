from dash import Dash
from predictor_parser import PredictorParser, DataStore
from layout import serve_layout
from callbacks import register_callbacks
import threading
import time

log_path = "/mnt/c/Users/aherb/Desktop/Thesis/hacc-io/predictor_output.txt"

ds = DataStore()
parser = PredictorParser(log_path, ds)

# Start parser thread
threading.Thread(target=parser.watch_file, daemon=True).start()

# Small delay to wait for first logs to load (or you can reload manually)
time.sleep(1)

# Get only real, active worker IDs
initial_workers = list(ds.get_all_data()[0].keys())

app = Dash(__name__)
app.layout = serve_layout(worker_ids=initial_workers)
register_callbacks(app, ds)

if __name__ == "__main__":
    app.run(debug=True)

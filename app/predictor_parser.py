import re
from collections import defaultdict
import threading
import time

class DataStore:
    def __init__(self):
        self.lock = threading.Lock()
        self.data = defaultdict(list)
        self.change_points = defaultdict(list)

    def add_segment(self, worker, freq, start, end):
        with self.lock:
            self.data[worker].append({'freq': freq, 'start': start, 'end': end})

    def add_change_point(self, worker, time):
        with self.lock:
            self.change_points[worker].append(time)

    def get_all_data(self):
        with self.lock:
            return dict(self.data), dict(self.change_points)

class PredictorParser:
    def __init__(self, filepath, datastore):
        self.filepath = filepath
        self.ds = datastore
        self.last_pos = 0
        self.worker = None
        self.freq = None

    def parse_line(self, line):
        match_worker = re.search(r'\(#(\d+)\)', line)
        if match_worker:
            self.worker = int(match_worker.group(1))

        if 'Dominant freq' in line:
            match = re.search(r'Dominant freq (\d+\.\d+)', line)
            if match:
                self.freq = float(match.group(1))

        if 'Time window' in line:
            match = re.search(r'\[(\d+\.\d+),(\d+\.\d+)\]', line)
            if match and self.freq is not None and self.worker is not None:
                start, end = float(match.group(1)), float(match.group(2))
                self.ds.add_segment(self.worker, self.freq, start, end)

        if 'CHANGE_POINT' in line:
            match = re.search(r'CHANGE_POINT (\d+\.\d+)', line)
            if match and self.worker is not None:
                self.ds.add_change_point(self.worker, float(match.group(1)))

    def watch_file(self):
        while True:
            with open(self.filepath, 'r') as f:
                f.seek(self.last_pos)
                for line in f:
                    self.parse_line(line)
                self.last_pos = f.tell()
            time.sleep(1)  # Poll every second

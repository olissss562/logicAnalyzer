import time
from saleae import automation
import os.path
from datetime import datetime
from typing import Tuple, List
import json
import argparse
from config import *
from analyzer import Analyzer
from channel import MeasuredChannel

t = time.process_time()

CONFIG_PATH = "./config.json"
OUTPUT_PATH = "./output"

parser = argparse.ArgumentParser()
parser.add_argument("-o", "--output", dest="output", type=str,
                    help="Output directory path")

parser.add_argument("-c", "--config", dest="config", type=str,
                    help="Configuration path")

args = parser.parse_args()

if args.output is not None:
    OUTPUT_PATH = args.output

if args.config is not None:
    CONFIG_PATH = args.config

if not os.path.isfile(CONFIG_PATH):
    config = AnalyzerConfig(channels=[
        AnalyzerChannel(name="Example", index=1, threshold=[1, 3.3])
    ])

    with open(CONFIG_PATH, "w") as f:
        f.write(json.dumps(config.to_dict(), indent=2))

    print(f"No configuration file found, created an example in {CONFIG_PATH}")
    exit(1)

with open(CONFIG_PATH, "r") as f:
    buffer = f.read()
    config = AnalyzerConfig.from_json(buffer)

measured_channels = []

for config_channel in config.channels:
    measured_channels.append(MeasuredChannel(config_channel.name, config_channel.index, tuple(config_channel.threshold)))

a = Analyzer(measured_channels)
a.analyze(measure_seconds=0.000001, output_path=OUTPUT_PATH)

a.write_data_to_txt(OUTPUT_PATH)


for channel in a.channels:
    print(f'{channel.name}, Channel {channel.channel}')
    print(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Mimo threshold: {channel.is_out_of_bounds()}')

elapsed = time.process_time() - t
print(f'Processing elapsed {elapsed}s')


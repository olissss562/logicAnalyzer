import os.path
from pathlib import Path
from datetime import datetime
import json
import argparse
from config import *
from stage_manager import StageManager

LOGIC_PATH = Path("C:\\Program Files\\Logic\\Logic.exe")
CONFIG_PATH = Path("./config.json")  
OUTPUT_PATH = Path(f"./output/output-{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}")

def load_config(config_path: Path) -> AnalyzerConfig:
    if not CONFIG_PATH.exists():
        raise Exception(f"No configuration file found")

    with open(CONFIG_PATH, "r", encoding='utf-8') as f:
        buffer = f.read()
        config = AnalyzerConfig.from_json(buffer)

    return config



def main():
    global LOGIC_PATH
    global OUTPUT_PATH
    global CONFIG_PATH

    parser = argparse.ArgumentParser()
    parser.add_argument("-o", "--output", dest="output", type=Path,
                        help="Output directory path")

    parser.add_argument("-c", "--config", dest="config", type=Path,
                        help="Configuration path")
    
    parser.add_argument("-s", "--stage", dest="stage", type=str,
                        help="Run single stage")

    args = parser.parse_args()

    if args.output is not None:
        OUTPUT_PATH = args.output

    if args.config is not None:
        CONFIG_PATH = args.config

    config = load_config(CONFIG_PATH)

    stage_manager = StageManager(config, output_path=OUTPUT_PATH, logic_path=LOGIC_PATH)

    stage = args.stage

    if stage is not None:
        if stage.isdigit():
            stage = int(stage)

        stage_manager.run_stage(stage)
    else:
        stage_manager.run_all()

if __name__ == '__main__':
    main()

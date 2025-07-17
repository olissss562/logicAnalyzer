from pathlib import Path
from datetime import datetime
import argparse
from utils.config_handler import Output, Config
from utils.config import *
from utils.stage_manager import StageManager
from colorama.ansi import Fore as txtclr
import json
import sys

LOGIC_PATH = Path("C:\\Program Files\\Logic\\Logic.exe")
PATH_SUFFIX = f"/output/output-{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}"

with open("./paths.json", "r", encoding="utf-8") as f:
    data = json.load(f)
    CONFIG_PATH = (data["config_path"])

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)
    OUTPUT_PATH = data["default_output"]


def config_loader(config_path: Path) -> AnalysisConfig:
    """
    Loads the analyzer configuration from a JSON file.

    Args:
        config_path (Path): Path to the configuration file.

    Returns:
        AnalyzerConfig: Loaded analyzer configuration.

    Raises:
        Exception: If the configuration file does not exist.
    """

    with open("./paths.json", "r", encoding="utf-8") as f:
        buffer = json.load(f)
        config_path = buffer['config_path']
        print(config_path)

    if not Path(config_path).exists():
        raise Exception(f"Wrong path to config. Path you entered " + txtclr.RED + f"{config_path}" + txtclr.RESET)

    with open(config_path, "r", encoding='utf-8') as f:
        buffer = f.read()
        config = AnalysisConfig.from_json(buffer)

    return config

def main():
    """
    Main entry point for the logic analyzer automation script.
    Parses command-line arguments, loads configuration, and runs the selected stage(s).
    """

    parser = argparse.ArgumentParser()
    parser.add_argument("-o", "--output", dest="output", type=str,
                        help="Output will be saved here, but just one time.")

    parser.add_argument("-co", "--change-output", dest="change_output", action="store_true", 
                        help="Changes default output directory.")

    parser.add_argument("-cc", "--change-config", dest="change_config", action="store_true", 
                        help="Changes default configuration file")

    parser.add_argument("-cn", "--change-config-name", dest="change_config_name", type=str, 
                        help="Changes configuration file name")

    parser.add_argument("-n", "--config-name", dest="config_name", action="store_true", 
                        help="Show saleae measuring tool configuration file name")

    parser.add_argument("-c", "--config", dest="config", type=Path,
                        help="Loads measuring form this config, but only this measuring, otherwise default is used. Use -cc to change permanently")

    parser.add_argument("-s", "--stage", dest="stage", type=str,
                        help="Run single stage. Use either index of the stage or stage name")
    args = parser.parse_args()

    if args.config_name:
        Config.show_name(CONFIG_PATH)

    if args.change_config_name:
        Config.change_config_name(CONFIG_PATH, args.change_config_name)

    if args.change_output:
        Output.change_output_path(CONFIG_PATH)

    if args.change_config:
        Config.change_config_path(CONFIG_PATH)


    output_path = Path(args.output + PATH_SUFFIX )if args.output else OUTPUT_PATH
    output_path = Path(output_path + PATH_SUFFIX)

    config_path = args.config if args.config else CONFIG_PATH

    print(f"Using config {config_path}")
    config = config_loader(config_path)

    #if logic2 software is installed in any other location than program files, it will cause problems
    stage_manager = StageManager(config, output_path, LOGIC_PATH)

    stage = args.stage

    if stage is not None:
        if stage.isdigit():
            stage = int(stage)

        stage_manager.run_stage(stage)
    else:
        stage_manager.run_all()

if __name__ == '__main__':
    main()
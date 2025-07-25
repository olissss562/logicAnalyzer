from pathlib import Path
from datetime import datetime
import argparse
from utils.config_handler import Output, Config
from utils.config import *
from utils.stage_manager import StageManager
from colorama.ansi import Fore as txtclr
import json
from sys import exit


PATH_SUFFIX = f"/output/output-{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}"


@staticmethod
def json_loader(action: str, file_path: Path) -> dict:

    if Path(file_path).exists():
        with open(file=file_path, mode=action, encoding="utf-8") as f:
            data = json.load(f)
            return data
    else:
        raise Exception(f"Path does not exist: {file_path}")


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
    if not Path(config_path).exists():
        raise Exception(
            f"Wrong path to config. Path you entered "
            + txtclr.RED
            + f"{config_path}"
            + txtclr.RESET
        )
    buffer = json_loader(action="r", file_path=config_path)
    try:
        config: AnalysisConfig = AnalysisConfig.from_dict(buffer)
    except KeyError as e:
        print(f"Missing key in config: {e}")
        exit(1)
    return config





def main():
    """
    Main entry point for the logic analyzer automation script.
    Parses command-line arguments, loads configuration, and runs the selected stage(s).
    """

    # arguments definition
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-o",
        "--output",
        dest="output",
        type=str,
        help="Output will be saved here, but just one time.",
    )

    parser.add_argument(
        "-co",
        "--change-output",
        dest="change_output",
        action="store_true",
        help="Changes default output directory.",
    )

    parser.add_argument(
        "-cc",
        "--change-config",
        dest="change_config",
        action="store_true",
        help="Changes default configuration file",
    )

    parser.add_argument(
        "-cn",
        "--change-config-name",
        dest="change_config_name",
        type=str,
        help="Changes configuration file name",
    )

    parser.add_argument(
        "-n",
        "--config-name",
        dest="config_name",
        action="store_true",
        help="Show saleae measuring tool configuration file name",
    )

    parser.add_argument(
        "-c",
        "--config",
        dest="config",
        type=Path,
        help="Loads measuring form this config, but only for this measuring, otherwise default is used. Use -cc to change permanently",
    )

    parser.add_argument(
        "-s",
        "--stage",
        dest="stage",
        type=str,
        help="Run single stage. Use either index of the stage or stage name",
    )
    args = parser.parse_args()

    if args.change_config:
        try:
            Config.change_config_path()
        except Exception as e:
            print(f"Could not change configuration file. error: {e}")
            exit()

    # getting config file path from paths.json 
    try:
        data = json_loader(action="r", file_path="./paths.json")
        CONFIG_PATH = data["config_path"]
        if not Path(CONFIG_PATH).exists():
            print(f"Wrong configuration path in ./paths.json")
            exit()
    except Exception as e:
        print(f"Failed to open configuration file: error {e}")
        exit()

    #loading output path
    try:
        data = json_loader(action="r", file_path=CONFIG_PATH)
        OUTPUT_PATH = data["default_output"]
    except Exception as e:
        print(f"Failed loading output path: error {e}")
        exit()

    # argumetns functions
    if args.config_name:
        Config.show_name(CONFIG_PATH)

    if args.change_config_name:
        Config.change_config_name(CONFIG_PATH, args.change_config_name)

    if args.change_output:
        Output.change_output_path(CONFIG_PATH)

    OUTPUT_PATH = Path(args.output) if args.output else OUTPUT_PATH
    OUTPUT_PATH = Path(OUTPUT_PATH + PATH_SUFFIX)

    CONFIG_PATH = args.config if args.config else CONFIG_PATH

    conf_name = json_loader(action="r", file_path=CONFIG_PATH)["config_name"]

    print(f"Using configuration: {conf_name}")

    # loading config into py object
    conf = config_loader(CONFIG_PATH)


    # if logic2 software is installed in any other location than program files, it will cause problems
    stage_manager = StageManager(conf, OUTPUT_PATH)

    stage = args.stage

    # arg handeling for stage
    if stage is not None:
        if stage.isdigit():
            stage = int(stage)

        stage_manager.run_stage(to_run=stage)
    else:
        stage_manager.run_all()


if __name__ == "__main__":
    print("INITIALIZATION")
    main()

"""    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}")
"""

from pathlib import Path
import argparse
from core.config_handler import Output, Config
from core.config import *
from core.stage_manager import StageManager
from colorama.ansi import Fore as txtclr
from colorama import init
init(strip=False, convert=False, autoreset=True)
from saleae.automation import Manager
import json
from sys import exit
from grpc._channel import _InactiveRpcError
from saleae.automation.errors import MissingDeviceError
import traceback
import platform
from core import rainbow_print
from tkinter import Tk, filedialog



def get_init() -> str:
    with open(file="./init", mode="r") as init:
        return Path(init.read())

RUN_FILE = get_init()
RUN_TEMPLATE = {"output_path": "", "config_path": "", "logic_path": "", "device_id": ""}

def json_loader(file_path: Path) -> dict:
    """loads any json file and returns it as dict

    Args:
        file_path (Path): pretty self-descriptive dont u think?

    Raises:
        Exception: paths does not exist exception

    Returns:
        dict: contents of json file in dict
    """
    if Path(file_path).exists():
        with open(file=file_path, mode="r", encoding="utf-8") as f:
            data = json.load(f)
            return data
    else:
        raise Exception(f"Path does not exist: {file_path}")

def change_run_path(): 
    root = Tk()
    root.withdraw()

    file_name = filedialog.askopenfilename(title="select your script configuration")

    if not file_name:
        exit("Closed filedialog")

    with open(file="init", mode="w") as init:
        init.write(str(file_name))
    exit(txtclr.GREEN+"\nSuccesfully changed script configuration file!\n"+txtclr.RESET)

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
    buffer = json_loader(file_path=config_path)
    try:
        config: AnalysisConfig = AnalysisConfig.from_dict(buffer)
    except KeyError as e:
        print(f"Missing key in config: {e}")
        exit(1)
    return config

def change_run():
    run = json_loader(RUN_FILE)

    print(f"{txtclr.GREEN}Set Saleae device_id{txtclr.RESET}")
    run["device_id"] = Output.get_device_id()
    run = json_loader(RUN_FILE)
    print("")

    print(f"{txtclr.GREEN}Set new path to logic app{txtclr.RESET}")
    Config.logic_app_path()
    run = json_loader(RUN_FILE)

    print(f"{txtclr.GREEN}Set new path to config{txtclr.RESET}")
    Config.change_config_path()
    # reload the run file in case output path needs to be changed too
    run = json_loader(RUN_FILE)

    print(f"{txtclr.GREEN}Set new path for output{txtclr.RESET}")
    Output.set_path_to_default(run=run, path=RUN_FILE)
    exit()

def set_run():
    # sets ./run.json
    run = json_loader(RUN_FILE)
    if not run["device_id"]:
        print(f"{txtclr.GREEN}Set Saleae device_id{txtclr.RESET}")
        run["device_id"] = Output.get_device_id()
        Output.save_config(file=run, path=RUN_FILE)
        print("")

    #this parametry is mainly for linux since windows finds logic app automaticaly
    if platform.system() == "Linux":
        if not run["logic_path"] or not Path(run["logic_path"]).exists():
            print(f"{txtclr.GREEN}Set new path to logic app{txtclr.RESET}")
            Config.logic_app_path()
            run = json_loader(RUN_FILE)

    if not run["config_path"] or not Path(run["config_path"]).exists():
        print(f"{txtclr.GREEN}Set new path to config{txtclr.RESET}")
        Config.change_config_path()
        # reload the run file in case output path needs to be changed too
        run = json_loader(RUN_FILE)

    if not run["output_path"] or not Path(run["output_path"]).exists():
        print(f"{txtclr.GREEN}Set new path for output{txtclr.RESET}")
        Output.set_path_to_default(run=run, path=RUN_FILE)
    exit()

def check_if_can_start():
    try:
        exceptions = []
        run = json_loader(RUN_FILE)
        if not run["device_id"]:
            exceptions.append(Exception(f"device_id not set in {RUN_FILE}."))

        #the same thing as mentioned before
        if platform.system() == "Linux":
            if not run["logic_path"] or not Path(run["logic_path"]).exists():
                exceptions.append(Exception(f"logic_path not set correctly in {RUN_FILE}."))

        if not run["config_path"] or not Path(run["config_path"]).exists():
            exceptions.append(
                Exception(f"config_path not set correctly in {RUN_FILE}.")
            )

        if not run["output_path"] or not Path(run["output_path"]).exists():
            exceptions.append(
                Exception(f"output_path not set correctly in {RUN_FILE}.")
            )

        return exceptions
    except:
        raise Exception(0, f"Corrupted file. Refreshing...")


def initialization():
    """Checks if app variables are available, and repaires them if needed."""
    if str(RUN_FILE) == '.':
        print("You must first enter path to script configuration file! Create empty json file like \"run.json\", that will be your configuration file.")
        change_run_path()

    try:
        exceptions = check_if_can_start()
        if len(exceptions) > 0:
            for exc in exceptions:
                print(exc)
            set_run()
            exit(1)
    except Exception as e:
        print(e.args[1])
        if e.args[0] == 0:
            Output.save_config(RUN_TEMPLATE, RUN_FILE)
            exit("Succesfully repaired run.json, start script again.")

def start():
    """
    Main entry point after initialization, starts all measurings
    """
    # argumetns functions
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "serial_number",
        nargs="?",
        type=str,
        help="Compulsory argument. Program won't start without it, due to unclassified output.",
    )

    parser.add_argument(
        "-csc",
        "--change-script-configuration",
        dest="change_script_configuration",
        action="store_true",
        help="Change which script configuration will be used. Use in case you use many analyzers, output paths or analyzis configurations. Don't use if not needed, might make a mess in files."
    )

    parser.add_argument(
        "-st",
        "--start-up",
        dest="start_up",
        action="store_true",
        help="Repaires starting of script. Use when you want to start using different configuration file.",
    )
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
        "-id",
        "--device-id-change",
        dest="change_device_id",
        action="store_true",
        help="Change device id."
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

    if args.start_up:
        change_run()
    
    if args.change_script_configuration:
        change_run_path()
        exit()

    if args.change_device_id:

        run = json_loader(RUN_FILE)
        run["device_id"] = Output.get_device_id()  
        Output.save_config(run, RUN_FILE)
        return "Device changed."

    if args.change_output:
        try:
            Output.change_output_path(RUN_FILE)
            exit("Default output changed.")
        except Exception as e:
            exit(f"Error while changing default output path: {e}")

    initialization()

    # getting config file path from run.json
    try:
        with open(file=RUN_FILE, mode="r") as run:
            run_data = json.load(run)
            CONFIG_PATH: Path = Path(run_data["config_path"])
            OUTPUT_PATH: Path = Path(run_data["output_path"])
            LOGIC_PATH: Path = Path(run_data["logic_path"])
            DEVICE_ID: str = run_data["device_id"]
    except KeyError as e:
        exit(f"Failed to open configuration file: {e}")

    if args.change_config:
        try:
            Config.change_config_path()
            exit("Config changed.")
        except Exception as e:
            print(f"Could not change configuration file. {e}")
            exit()

    OUTPUT_PATH = Path(args.output) if args.output else OUTPUT_PATH
    CONFIG_PATH = args.config if args.config else CONFIG_PATH

    if args.change_config_name:
        try:
            Config.change_config_name(CONFIG_PATH, args.change_config_name)
            exit("Configuration file name changed.")
        except Exception as e:
            exit(f"Error happend while changing configuration file name: {e}")

    if args.config_name:
        Config.show_name(CONFIG_PATH)

    if not args.serial_number:
        exit(f"{txtclr.RED}Serial number must be entered!{txtclr.RESET} see --help.")

    configuration = json_loader(file_path=CONFIG_PATH)

    device_name = configuration["device_name"]
    conf_name = configuration["config_name"]

    PATH_SUFFIX = Path(f"{conf_name}-{args.serial_number}")

    OUTPUT_PATH = OUTPUT_PATH / PATH_SUFFIX

    print(f"{txtclr.LIGHTGREEN_EX}Using configuration:{txtclr.RESET} {conf_name}, made for {device_name}")
    print(f"{txtclr.LIGHTGREEN_EX}Output path:{txtclr.RESET} {OUTPUT_PATH}")

    conf = config_loader(CONFIG_PATH)


    stage_manager = StageManager(config=conf, output_path=OUTPUT_PATH)

    stage = args.stage

    try:
        with Manager.connect(
            port=10430,
            connect_timeout_seconds=1,
            grpc_channel_arguments=[("grpc.enable_http_proxy", 0)],
        ) as manager:

            if stage is not None:
                if stage.isdigit():
                    stage = int(stage)
                stage_manager.run_stage(
                    to_run=stage,
                    manager=manager,
                    device_id=DEVICE_ID
                )

            else:
                stage_manager.run_all(
                    manager=manager,
                    device_id=DEVICE_ID,
                )
    except Exception as e:
        if type(e) is _InactiveRpcError:
            print(f"\n{txtclr.RED}Could not connect to logic{txtclr.RESET}\n")
        elif type(e) is MissingDeviceError:
            exit(
                f"Make sure Saleae analyzer is connected. \n   If it is, use {txtclr.GREEN}{Path(__file__).name}{txtclr.RESET} -st and enter correct serial number."
            )
        else:
            exit()

        try:
            print(f"{txtclr.GREEN}Starting logic{txtclr.RESET}\n")
            with Manager.launch(port=10430,
                                application_path=LOGIC_PATH or None) as manager:

                if stage is not None:
                    if stage.isdigit():
                        stage = int(stage)
                    stage_manager.run_stage(
                        to_run=stage,
                        manager=manager,
                        device_id=DEVICE_ID
                    )

                else:
                    stage_manager.run_all(
                        manager,
                        device_id=DEVICE_ID
                    )
        except Exception as e:
            if type(e) is MissingDeviceError:
                exit(
                    f"Make sure Saleae analyzer is connected. \n   If it is, use {txtclr.GREEN}{Path(__file__).name}{txtclr.RESET} -st and enter correct serial number."
                )
            elif type(e) is _InactiveRpcError:
                exit(f"Try launching Logic beforehand if you keep seeing this error.")
            else:
                exit(
                    f"Something went terribly wrong, do not contact me -OP.     error:{e}"
                )

if __name__ == "__main__":
    try: 
        print(txtclr.BLUE + "STARTING UP\n" + txtclr.RESET)
        start()
        rainbow_print("\nThis is everything!")
    except KeyboardInterrupt:
        rainbow_print("\n\nStopping processes...")
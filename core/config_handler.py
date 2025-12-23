import json
import sys
import platform
from pathlib import Path
from os import makedirs
import tkinter as tk
from tkinter import filedialog, messagebox
from saleae.automation import Manager
import logging
logging.getLogger('saleae').setLevel(logging.CRITICAL)
from colorama import Fore
import grpc._channel as er

class Output:
    """
    utils for output handling
    """

    @classmethod
    def get_device_id(cls) -> str:
        try:
            with Manager.connect(port=10430, connect_timeout_seconds=2) as man:
                devices = man.get_devices()
                if len(devices) == 0:
                    print(Fore.RED+"NO DEVICE CONNECTED"+Fore.RESET)
                    exit()
                i = 0
                for d in devices:
                    print(f"[{i}]: {d.device_id}")
                
                device_index = int(input("Choose a device(like 0,1,2...): "))
                return devices[device_index].device_id
        except er._InactiveRpcError:
            exit("Start logic app first.")


    @classmethod
    def load_config(cls, config_path: Path):
        """
        Loads the analyzer configuration from a JSON file.

        Args:
            config_path (Path): Path to the configuration file.

        Returns:
            dict: config file contents.

        Raises:
            Exception: If the configuration file does not exist.
        """
        config_path = Path(config_path)
        if not config_path.exists():
            raise Exception(f"Wrong path to config. Path you entered {config_path}")

        with config_path.open("r", encoding="utf-8") as f:
            config = json.load(f)
            return config

    @classmethod
    def save_config(cls, file: dict, path: Path):
        """
        Saves the configuration dictionary to a JSON file.
        """
        path = Path(path)
        with path.open("w", encoding="utf-8") as f:
            json.dump(file, f, indent=1)

    @classmethod
    def change_output_path(cls, run_file: Path):
        """
        Opens a folder selection dialog for the user to choose an output directory.

        Returns:
            Path: Path to the selected output directory, or raises if cancelled.
        """
        root = tk.Tk()
        root.withdraw()

        folder_path = filedialog.askdirectory(title="Select output folder")
        root.destroy()

        if not folder_path:
            raise Exception("NO PATH LOADED")

        config_path = Path(run_file)
        try:
            run = cls.load_config(config_path)
            run["output_path"] = folder_path
            cls.save_config(file=run, path=config_path)
            messagebox.showinfo(title="Output path changed", message="Output path changed.")
            sys.exit("Output path changed.")
        except Exception:
            raise

    @classmethod
    def set_path_to_default(cls, run: dict, path: Path):
        conf_name = ""
        with open(run["config_path"], "r", encoding="utf-8") as f:
            conf = json.load(f)
            conf_name = conf.get("config_name", "")

        run["output_path"] = str(Path.home() / "Documents" / "SaleaeMeasurings" / conf_name)
        try:
            makedirs(run["output_path"], exist_ok=True)
        except Exception as e:
            print(f"Error while creating main output folder in documents. {e}")
        cls.save_config(file=run, path=path)
        print(f"output_path: {run['output_path']}\n")


class Config:
    """
    Config handling class
    """

    @classmethod
    def change_config_path(cls):
        root = tk.Tk()
        root.withdraw()

        while True:
            config_path = filedialog.askopenfilename(
                title="Select config file",
                filetypes=[("JSON files", "*.json"), ("All files", "*")],
                defaultextension=".json",
            )

            if not config_path:
                root.destroy()
                raise Exception("NO PATH LOADED")

            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception as e:
                messagebox.showwarning("Warning", f"Failed to read JSON: {e}")
                # try again
                continue

            if not data.get("stages"):
                messagebox.showwarning("Warning", "Not saleae measuring tool configuration file")
                # loop again to let user pick another file
                continue

            # write to ./run.json
            try:
                run_path = Path("./run.json")
                if not run_path.exists():
                    # create a minimal run.json if missing
                    run_data = {}
                else:
                    with run_path.open("r", encoding="utf-8") as f:
                        run_data = json.load(f)

                run_data["config_path"] = config_path
                with run_path.open("w", encoding="utf-8") as f:
                    json.dump(run_data, f, indent=1)

                print(f"config path: {run_data['config_path']}\n")
                root.destroy()
                return
            except Exception as e:
                root.destroy()
                raise

    @classmethod
    def change_config_name(cls, config_path: Path, new_name: str):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not data.get("config_name"):
                    messagebox.showwarning("Warning", "Not saleae measuring tool configuration file")
                data["config_name"] = new_name
                with open(config_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)
                sys.exit(f"config name changed to: {new_name}")
        except Exception:
            raise

    @classmethod
    def show_name(cls, config_path: Path):
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            sys.exit(f"config name: {data['config_name']}")

    @classmethod
    def logic_app_path(cls):
        # writes path to logic app to run.json
        try:
            root = tk.Tk()
            root.withdraw()

            if platform.system() == "Linux":
                logic_path = filedialog.askopenfilename(
                    title="Select logic app",
                    filetypes=[("All files", "*"), ("All with dot", "*.*")],
                )
                if not logic_path:
                    root.destroy()
                    raise Exception("NO PATH LOADED")

                run_path = Path("./run.json")
                if run_path.exists():
                    with run_path.open("r", encoding="utf-8") as f:
                        file = json.load(f)
                else:
                    file = {}

                file["logic_path"] = logic_path
                with run_path.open("w", encoding="utf-8") as data:
                    json.dump(file, data, indent=5)
                    print(f"logic path: {logic_path}\n")

            elif platform.system() == "Windows":
                logic_path = filedialog.askopenfilename(
                    title="Select logic app",
                    filetypes=[("Executable", "*.exe"), ("All files", "*")],
                    defaultextension=".exe",
                )
                if not logic_path:
                    root.destroy()
                    raise Exception("NO PATH LOADED")

                run_path = Path("./run.json")
                if run_path.exists():
                    with run_path.open("r", encoding="utf-8") as f:
                        file = json.load(f)
                else:
                    file = {}

                file["logic_path"] = logic_path
                with run_path.open("w", encoding="utf-8") as data:
                    json.dump(file, data, indent=5)
                    print(f"logic path: {logic_path}\n")

            else:
                # fallback for other systems
                logic_path = filedialog.askopenfilename(title="Select logic app")
                if not logic_path:
                    root.destroy()
                    raise Exception("NO PATH LOADED")
                run_path = Path("./run.json")
                if run_path.exists():
                    with run_path.open("r", encoding="utf-8") as f:
                        file = json.load(f)
                else:
                    file = {}
                file["logic_path"] = logic_path
                with run_path.open("w", encoding="utf-8") as data:
                    json.dump(file, data, indent=5)
                    print(f"logic path: {logic_path}\n")

            root.destroy()
        except Exception as e:
            # use messagebox to inform user but also print error
            try:
                messagebox.showerror("Error", str(e))
            except Exception:
                pass
            print(e)


if __name__ == "__main__":
    try:
        Config.logic_app_path()
    except Exception as e:
        print(f"Error: {e}")

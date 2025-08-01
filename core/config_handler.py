from tkinter import Tk, messagebox
from tkinter import filedialog
from pathlib import Path
from colorama import Fore as clr
import json
import sys


class Output:
    """
    utils for output handling
    """

    @classmethod
    def load_config(cls, config_path: Path):
        """
        Loads the analyzer configuration from a JSON file.

        Args:
            config_path (Path): Path to the configuration file.

        Returns:
            json: config file with key(str) and values.

        Raises:
            Exception: If the configuration file does not exist.
        """
        if not config_path.exists():
            raise Exception(
                f"Wrong path to config. Path you entered "
                + clr.RED
                + f"{config_path}"
                + clr.RESET
            )

        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
            return config

    @classmethod
    def save_config(cls, config: dict, config_path: Path):
        """
        Saves the configuration dictionary to a JSON file.

        Args:
            config (dict): Configuration data to save.
            config_path (Path): Path to the JSON config file.
        """
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4)

    @classmethod
    def change_output_path(cls, config_path: Path):
        """
        Opens a folder selection dialog for the user to choose an output directory.

        Returns:
            Path: Path to the selected output directory, or None if cancelled.
        """
        config_path = Path(config_path)
        root = Tk()
        root.withdraw()  # Hide the main window
        folder_path = filedialog.askdirectory(title="Select output folder")
        root.destroy()
        if not folder_path:
            raise Exception(f"{clr.RED}NO PATH LOADED{clr.RESET}")

        try:
            config = cls.load_config(config_path)
            config["default_output"] = folder_path
            cls.save_config(config=config, config_path=config_path)
            sys.exit("Output path changed")
        except Exception as e:
            print(f"Error loading config: {e}")


class Config:
    """
    Config handling class
    """

    @classmethod
    def change_config_path(cls):
        root = Tk()
        root.withdraw()
        config_path = filedialog.askopenfilename(
            title="Select config file", filetypes=[("JSON Files", "*.json")]
        )
        root.destroy()

        if not config_path:
            raise Exception(f"{clr.RED}NO PATH LOADED{clr.RESET}")
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not data.get("stages"):
                root = Tk()
                root.withdraw()
                messagebox.showwarning(
                    "Warning", "Not saleae measuring tool configuration file"
                )
                root.destroy()
                cls.change_config_path()

        with open("./run.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            data["config_path"] = config_path

        with open("./run.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
            sys.exit("config_path changed")

    @classmethod
    def change_config_name(cls, config_path: Path, new_name: str):
        """Changes name of config file

        Arguments:
            config_path
        """
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not data.get("config_name"):
                root = Tk()
                root.withdraw()
                messagebox.showwarning(
                    "Warning", "Not saleae measuring tool configuration file"
                )
                root.destroy()
            data["config_name"] = new_name
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            sys.exit(f"config name changed to: {new_name}")

    @classmethod
    def show_name(cls, config_path: Path):
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            sys.exit(f"config name: {data["config_name"]}")

    @classmethod
    def logic_app_path(cls):
    #writes path to logic app  to run.json
        logic_path = filedialog.askopenfilename(filetypes=[("AppImage", "*.AppImage")])
        with open(file="./run.json", mode="r") as f:
            f["logic_path"] = logic_path

            with open(mode="w", file="./run.json") as data:
                json.dump(f, data, indent=5)
                print(f"logic path: {logic_path} setted to ./run.json ")
        sys.exit()


"""if __name__ == "__main__":
    o = Output

    try:
        o.change_output_path()
    
    except Exception as e:
        print(f"Error while changing output directory: {e}")"""


if __name__ == "__main__":
    try:
        Config.change_config_path()
    except Exception as e:
        print(f"Error while changing config path: {e}")

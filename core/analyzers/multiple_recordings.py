from pathlib import Path
from core.channel import Basic
from saleae.automation import Manager
from core.analyzers.base_analyzer import BaseAnalyzer
from colorama import Fore
from core.binary_parser import SaleaeBinaryParser
from typing import Dict
from os import remove, rmdir, listdir
from os.path import dirname
from core import take_scrn
from core import rainbow_print
from saleae.automation import Manager

class MulitpleRecordingAnalyzer(BaseAnalyzer):
    def __init__(
        self,
        channels: tuple[Basic],
        output_path: Path,
        sample_rate: int | None,
        device_id: str | None,
        manager: Manager,
        stage_name: str,
    ):
        super().__init__(
            channels=channels,
            output_path=output_path,
            manager=manager,
            stage_name=stage_name,
            sample_rate=sample_rate,
            device_id=device_id,
        )
        self.parser = SaleaeBinaryParser()

    def analyze(self, duration: float):
        yes = ("y", "yes", "Y", "Yes", "ye", "Ye")
        no = ("n", "no", "No", "NO", "N")

        binary_data: Dict[str, Path] = self._capture(duration=duration)
        
        print(f"{Fore.BLUE}Finished{Fore.RESET}")
        self.manager.load_capture(filepath=str(f"{self.output_path}" + "/saleae_data.sal"))
        print(f"{Fore.BLUE}Data are loaded in Logic{Fore.RESET}")


        #deleting binary files
        dir_name = ""
        for name, path in binary_data.items():
            if dir_name == "":
                dir_name = dirname(path)
            if len(listdir(dir_name)) > 0:
                for name in listdir(dir_name):
                    p = Path(dir_name) / name
                    remove(p)
        rmdir(dir_name)


        while True:
            question = input(f"\nDo you want another measuring of {Fore.GREEN}{self.stage_name}{Fore.RESET}? Yes/No: ")
            if question in yes:
                binary_data: Dict[str, Path] = self._capture(duration=duration)
                print(f"{Fore.BLUE}Finished{Fore.RESET}")

                self.manager.load_capture(filepath=str(f"{self.output_path}" + "/saleae_data.sal"))
                print(f"{Fore.BLUE}Data are loaded in Logic{Fore.RESET}")

                #deleting binary files
                dir_name = ""
                for name, path in binary_data.items():
                    if dir_name == "":
                        dir_name = dirname(path)
                    if len(listdir(dir_name)) > 0:
                        for name in listdir(dir_name):
                            p = Path(dir_name) / name
                            remove(p)
                rmdir(dir_name)

            elif question in no:
                take_screen = input("Do you want to take screenshot of last measurment? Yes/No: ")
                if take_screen in yes:
                    if not self.output_path.exists():
                        rainbow_print("First do a measurment to screenshot. \nAgain..." )
                        self.analyze(duration=duration)
                    take_scrn(file=str(f"{self.output_path}" + "/saleae_data.sal"), port=10430, out=str(f"{self.output_path}" + f"/{self.stage_name}") )
                    break
                else: 
                    break
            else:
                print(f'Try again, "{question}" is not valid.')
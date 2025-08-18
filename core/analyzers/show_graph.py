from pathlib import Path
import os
from core.channel import ShowGraph
from shutil import get_terminal_size
from saleae.automation import Manager, LogicDeviceConfiguration, CaptureConfiguration, TimedCaptureMode
from core.analyzers.base_analyzer import BaseAnalyzer
from multiprocessing import Pool
import matplotlib.pyplot as plt
from colorama.ansi import Fore as clr

def parse_wrapper(args):
    parser, file_path = args
    return parser.parse_file(file_path)

class ShowGraphAnalyzer(BaseAnalyzer):
    def __init__(self, channels: tuple[ShowGraph], output_path: Path, sample_rate: int | None, device_id: str | None, manager: Manager, stage_name):
        super().__init__(         
            channels=channels,
            output_path=output_path,
            manager=manager,
            stage_name=stage_name,
            sample_rate=sample_rate,
            device_id=device_id
            )

    def analyze(self, duration: float):
        binary_data_folder_path: Path = self._capture(duration=duration)
        binary_file_paths: list[Path] = [
            Path(p) for p in self._analog_channel_path(analog_data_path=binary_data_folder_path)
        ]
        
        with Pool() as pool:
            results = pool.map(parse_wrapper, [(self.parser, path) for path in binary_file_paths])

        for idx, data in enumerate(results):
            channel: ShowGraph = self.channels[idx]
            channel.add_values(time_s=data.timeline, values=data.samples)
            self.write_data_to_txt(channel=channel)
            self.print_stats(channel=channel)

        self._plot_graph()

    def _plot_graph(self):
        timeline = self.channels[0].keys()  

        fig, ax = plt.subplots()
        ax.set_xlabel("timeline [s]")
        ax.set_ylabel("voltage [V]")
        plt.grid(visible=True)

        
        lines = []
        for channel in self.channels:
            line, = ax.plot(timeline, channel.values(), label=channel.name)
            lines.append(line)

        leg = ax.legend()

        for legline, legtext, origline in zip(leg.get_lines(), leg.get_texts(), lines):
            legline.set_picker(True)
            legtext.set_picker(True)   
            legline._line = origline
            legtext._line = origline

        def on_pick(event):
            legitem = event.artist
            origline = legitem._line
            visible = not origline.get_visible()
            origline.set_visible(visible)

            if isinstance(legitem, type(leg.get_lines()[0])):
                legitem.set_alpha(1.0 if visible else 0.2)
            else:
                legitem.set_alpha(1.0 if visible else 0.2)
                idx = leg.get_texts().index(legitem)
                leg.get_lines()[idx].set_alpha(1.0 if visible else 0.2)

            fig.canvas.draw()

        fig.canvas.mpl_connect("pick_event", on_pick)
        plt.show()

    def _capture(self, duration) -> Path:
        self.manager.connect()
        device_configuration = LogicDeviceConfiguration(
            enabled_analog_channels=self._pins(),
            analog_sample_rate=self.sample_rate
        )
        
        capture_configuration = CaptureConfiguration(
            capture_mode=TimedCaptureMode(duration_seconds=duration)
        )

        with self.manager.start_capture(
            device_configuration=device_configuration,
            device_id=self.device_id,
            capture_configuration=capture_configuration
            ) as capture:

            print(f"{clr.GREEN}\nStarting capture of: {self.stage_name}{clr.RESET}\n")
            capture.wait()

            sal_file_output = os.path.join(self.output_path, "saleae_data")
            bin_data_output = os.path.join(self.output_path, "binary_data")

            os.makedirs(bin_data_output, exist_ok=True)

            capture.export_raw_data_binary(directory=bin_data_output)

            capture.save_capture(filepath=sal_file_output)

            return Path(bin_data_output)


    def write_data_to_txt(self, channel: ShowGraph):
        """
        Writes filtered analog data for each channel to a text file.

        Args:
            channel (ShowGraph): Channel that is being measured.
        """

        file_name = f'{channel.name}_analyza.txt'
        analog_mereni_path = os.path.join(self.output_path, "analyza_mereni")

        os.makedirs(analog_mereni_path, exist_ok=True)

        file_path = os.path.join(analog_mereni_path, file_name)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(
                f"Kanál: {channel.name}, \nIndex kanálu: {channel.analog_index}\n"
            )
            f.write(
                f"Min: {channel.min():.2f}, \n"
                f"Average: {channel.average():.2f}, \n"
                f"Max: {channel.max():.2f}\n"
            )
            if channel.threshold[0] and channel.threshold[1] is not None:
                f.write(
                    f"thresholdy: ({channel.threshold[0]:.2f}V, {channel.threshold[1]:.2f}V)\n"
                )
                if (t := channel.is_out_of_bounds()):
                    f.write(
                        f"Přesažení thresholdů:\n"
                        f"  spodní o {t[0]:.2f}V\n"
                        f"  horní o {t[1]:.2f}V\n"
                    )
            if channel.noise_bound is not None:
                f.write(f"šum napětí: {channel.noise():.2f}V")


    def print_stats(self, channel: ShowGraph):
        """
        Prints statistics for all analog channels, including min, max, average, threshold test, and noise.
        """
        t_width = get_terminal_size().columns
        print(f"{'=' * t_width}\n")
        print(f"Nazev kanálu: {channel.name}, \nNa portu: {channel.analog_index}")
        print(
            f"Min: {channel.min():.2f}V, \n"
            f"Avg: {channel.average():.2f}V, \n"
            f"Max: {channel.max():.2f}V."
        )
        if (t := channel.is_out_of_bounds()) is not None: 
            print(f"Thresholdy {channel.threshold[0]}V a {channel.threshold[1]}V.")
            print(f"Spodní threshold přesažen o: {t[0]:.2f}V.\n"
                f"Horní threshold přesažen o: {t[1]:.2f}V.")
        if channel.noise_bound is not None:
            if (channel.noise() > channel.noise_bound):
                print(f"Signál přesáhl povolenou hranici: {channel.noise_bound} o {(channel.noise()-channel.noise_bound):.2f}V.\n")
            else:
                print(f"Signál nepřesáhl hranici {channel.noise_bound},\n pohyboval se v hranici {channel.noise():.2f}V.\n")

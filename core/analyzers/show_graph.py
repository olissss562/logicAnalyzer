from pathlib import Path
import os
from core.channel import ShowGraph
from shutil import get_terminal_size
from saleae.automation import Manager
from core.analyzers.base_analyzer import BaseAnalyzer
from multiprocessing import Pool
import matplotlib.pyplot as plt
from colorama.ansi import Fore as clr
from .base_analyzer import parse_wrapper
from os import remove, rmdir, listdir
from os.path import dirname


class ShowGraphAnalyzer(BaseAnalyzer):
    def __init__(
        self,
        channels: tuple[ShowGraph],
        output_path: Path,
        sample_rate: int | None,
        device_id: str | None,
        manager: Manager,
        stage_name,
    ):
        super().__init__(
            channels=channels,
            output_path=output_path,
            manager=manager,
            stage_name=stage_name,
            sample_rate=sample_rate,
            device_id=device_id,
        )

    def analyze(self, duration: float, mode: int, export_format: str):
        binary_data: Dict[str, Path] = self._capture(duration=duration)
        with Pool() as pool:
            results: list[AnalogData] = pool.map(
                parse_wrapper,
                [(self.parser, path, name) for name, path in binary_data.items()],
            )

        for data in results:
            for channel in self.channels:
                if data.channel_name == channel.name:
                    channel.add_values(time_s=data.timeline, values=data.samples)
                    self.write_data_to_txt(channel=channel)
                    self.print_stats(channel=channel)

        dir_name = ""
        for name, path in binary_data.items():
            if dir_name == "":
                dir_name = dirname(path)
            if len(listdir(dir_name)) > 0:
                for name in listdir(dir_name):
                    p = Path(dir_name) / name
                    remove(p)
        rmdir(dir_name)

        self._plot_graph(mode=mode, export_format=export_format)

    def _plot_graph(self, mode: int, export_format: str):
        """method for generating graphs in matplotlib

        Args:
            mode (int): only three modes
                0 : Graph with all channels is generated and then for each channel
                1 : Graph with all channels
                2 : Only graphs for each channel
            export_format (str): formats supported by matplolib for exporting
        """
        ouput = os.path.join(self.output_path, "analyza_mereni")

        formats = (
            "eps",
            "jpeg",
            "jpg",
            "pdf",
            "pgf",
            "png",
            "ps",
            "raw",
            "rgba",
            "svg",
            "svgz",
            "tif",
            "tiff",
            "webp",
        )
        if not export_format in formats:
            if export_format is None:
                print(f".svg used as export format")
            else:
                print(
                    f"{export_format} format is not supported by matplolib, options: {formats}\n svg used instead."
                )
            export_format = "svg"

        def _gen_em_lonely(
            self: ShowGraphAnalyzer, export_format: str, output: Path, show: bool
        ):
            for channel in self.channels:
                timeline = channel.keys()

                fig, ax = plt.subplots()
                ax.set_xlabel("timeline [s]")
                ax.set_ylabel("voltage [V]")
                plt.grid(visible=True)

                (line,) = ax.plot(timeline, channel.values(), label=channel.name)

                leg = ax.legend()

                for legline, legtext in zip(leg.get_lines(), leg.get_texts()):
                    legline.set_picker(True)
                    legtext.set_picker(True)
                    legline._line = line
                    legtext._line = line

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

                manager = plt.get_current_fig_manager()
                try:
                    manager.full_screen_toggle()
                except AttributeError:
                    try:
                        manager.window.showMaximized()
                    except Exception:
                        pass

                fig.savefig(f"{ouput}{channel.name}", format=export_format)

            if show:
                plt.show()

        def _gen_em_together(
            self: ShowGraphAnalyzer, export_format: str, output: Path, show: bool
        ):
            timeline = self.channels[0].keys()

            fig, ax = plt.subplots()
            ax.set_xlabel("timeline [s]")
            ax.set_ylabel("voltage [V]")
            plt.grid(visible=True)

            lines = []
            for channel in self.channels:
                (line,) = ax.plot(timeline, channel.values(), label=channel.name)
                lines.append(line)

            leg = ax.legend()

            for legline, legtext, origline in zip(
                leg.get_lines(), leg.get_texts(), lines
            ):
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

            manager = plt.get_current_fig_manager()
            try:
                manager.full_screen_toggle()
            except AttributeError:
                try:
                    manager.window.showMaximized()
                except Exception:
                    pass

            fig.savefig(f"{ouput}{self.stage_name}", format=export_format)

            if show:
                plt.show()

        if mode == 0:
            _gen_em_together(
                self=self, export_format=export_format, output=ouput, show=True
            )
            _gen_em_lonely(
                self=self, export_format=export_format, output=ouput, show=False
            )

        if mode == 1:
            _gen_em_together(
                self=self, export_format=export_format, output=ouput, show=True
            )

        if mode == 2:
            _gen_em_lonely(
                self=self, export_format=export_format, output=ouput, show=True
            )

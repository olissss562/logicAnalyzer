import array
import struct
from pathlib import Path
from typing import List
from io import BytesIO

TYPE_DIGITAL = 0
TYPE_ANALOG = 1
BINARY_IDENTIFIER = b"<SALEAE>"
MIN_SUPPORTED_VERSION = 0


class AnalogData:
    """
    Represents analog measurement data including timeline and sample values.

    Attributes:
        begin_time (float): The start time of the measurement.
        sample_rate (int): The sample rate in Hz.
        downsample_rate (int): The downsampling rate.
        num_samples (int): Number of samples.
        samples (List[float]): List of sample values.
        timeline (List[float]): List of time points for each sample.
    """

    def __init__(
        self,
        begin_time: float,
        sample_rate: int,
        downsample_rate: int,
        num_samples: int,
        samples: List[float],
    ):
        """
        Initializes the AnalogData object and generates the timeline.

        Args:
            begin_time (float): The start time of the measurement.
            sample_rate (int): The sample rate in Hz.
            downsample_rate (int): The downsampling rate.
            num_samples (int): Number of samples.
            samples (List[float]): List of sample values.
        """
        self.begin_time = begin_time
        self.sample_rate = sample_rate
        self.downsample_rate = downsample_rate
        self.num_samples = num_samples
        self.samples = samples
        self.timeline = []

        self.__generate_timeline()

    def __generate_timeline(self):
        """
        Generates the timeline for each sample based on the sample rate and downsampling.
        """
        for idx in range(self.num_samples):
            sample_num = idx * self.downsample_rate
            time = self.begin_time + (float(sample_num) / self.sample_rate)
            self.timeline.append(time)


class SaleaeBinaryParser:
    """
    Base class for parsing Saleae binary files.
    """

    def __init__(self):
        pass

    def parse_file(self, file_path: Path) -> AnalogData:
        """
        Parses a binary file and returns AnalogData.

        Args:
            file_path (Path): Path to the binary file.

        Returns:
            AnalogData: Parsed analog data.
        """
        self.filepath = file_path
        with open(file_path, "rb") as f:
            return self.parse(f)


class AnalogBinaryParser(SaleaeBinaryParser):
    """
    Parser for Saleae analog binary files.
    """

    def __init__(self):
        super().__init__()
        self.binary_data = None

    def parse(self, stream: BytesIO) -> AnalogData:
        """
        Parses the binary stream and returns AnalogData.

        Args:
            stream (BytesIO): Binary stream to parse.

        Returns:
            AnalogData: Parsed analog data.

        Raises:
            Exception: If the file is not a valid Saleae analog file.
        """
        print("Parsing file")
        identifier = stream.read(8)
        if identifier != BINARY_IDENTIFIER:
            raise Exception("Not a saleae file")

        version, datatype = struct.unpack("=ii", stream.read(8))

        if version != MIN_SUPPORTED_VERSION or datatype != TYPE_ANALOG:
            raise Exception("Unexpected data type: {}".format(datatype))

        begin_time, sample_rate, downsample, num_samples = struct.unpack(
            "=dqqq", stream.read(32)
        )

        samples = array.array("f")
        samples.fromfile(stream, num_samples)

        return AnalogData(begin_time, sample_rate, downsample, num_samples, samples)

    def print_stats(self):
        """
        Prints statistics about the parsed analog data.
        """
        if self.binary_data:
            print("Begin time: {}".format(self.binary_data.begin_time))
            print("Sample rate: {}".format(self.binary_data.sample_rate))
            print("Downsample: {}".format(self.binary_data.downsample_rate))
            print("Number of samples: {}".format(self.binary_data.num_samples))
            print("  {0:>20} {1:>10}".format("Time", "Voltage"))
        else:
            print("No data to print stats for.")

import array
import struct
import sys
import os
from pathlib import Path
from typing import List
from io import BytesIO
from channel import MeasuredChannel, MeasuredChannelAnalog, MeasuredChannelTrimmer


TYPE_DIGITAL = 0
TYPE_ANALOG = 1
BINARY_IDENTIFIER = b"<SALEAE>"
MIN_SUPPORTED_VERSION = 0

class AnalogData:
    def __init__(self, begin_time: float, sample_rate: int, downsample_rate: int, num_samples: int, samples: List[float]):
        self.begin_time = begin_time
        self.sample_rate = sample_rate
        self.downsample_rate = downsample_rate
        self.num_samples = num_samples
        self.samples = samples
        self.timeline = []

        self.__generate_timeline()


    def __generate_timeline(self):
        for idx in range(self.num_samples):
            sample_num = idx * self.downsample_rate
            time = self.begin_time + (float(sample_num) / self.sample_rate)
            self.timeline.append(time)

class SaleaeBinaryParser:
    def __init__(self, file_path: Path):
        self.file_path = file_path

    def parse_file(self, filename) -> AnalogData:
        with open(filename, 'rb') as f:
            return self.parse(f)

class AnalogBinaryParser(SaleaeBinaryParser):
    def __init__(self, file_path: Path):
        super().__init__(file_path)
        self.binary_data = None

    def parse(self, stream: BytesIO) -> AnalogData:
        identifier = stream.read(8)
        if identifier != BINARY_IDENTIFIER:
            raise Exception("Not a saleae file")

        version, datatype = struct.unpack('=ii', stream.read(8))

        if version != MIN_SUPPORTED_VERSION or datatype != TYPE_ANALOG:
            raise Exception("Unexpected data type: {}".format(datatype))

        begin_time, sample_rate, downsample, num_samples = struct.unpack('=dqqq', stream.read(32))

        samples = array.array("f")
        samples.fromfile(stream, num_samples)

        return AnalogData(begin_time, sample_rate, downsample, num_samples, samples)

    def parse_file(self, filename) -> AnalogData:
        for a in filename:
            with open(a, 'rb') as f:
                return self.parse(f)

    def print_stats(self):
        if self.binary_data: 
            print("Begin time: {}".format(self.binary_data.begin_time))
            print("Sample rate: {}".format(self.binary_data.sample_rate))
            print("Downsample: {}".format(self.binary_data.downsample_rate))
            print("Number of samples: {}".format(self.binary_data.num_samples))
            print("  {0:>20} {1:>10}".format("Time", "Voltage"))
        else:
            print("No data to print stats for.")

if __name__ == '__main__':
    data_path = Path('C:\\Users\\olive\\Desktop\\work\\logic-analyzer\\raw_data')
    filepath = Path("C:\\Users\\olive\\Desktop\\work\\logic-analyzer\\raw_data\\analog_1.bin")

    p = AnalogBinaryParser(file_path=data_path)
    p.parse_file(filename=filepath)
    p.print_stats()
    p.returning_data()
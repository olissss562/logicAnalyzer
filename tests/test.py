import subprocess
from pathlib import Path


subprocess.Popen([
    str("/usr/bin/saleae-logic2"),
    str("/home/thabiganiga/Documents/SaleaeMeasurings/PSI25309/PSI25309-0/stage_I2C_in/saleae_data.sal")
])
import sys
import os
# Add the parent directory (logic-analyzer) to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.tools.file_opener import sal_file_opener

OUTPUT_PATH = "C:\\Users\\Shaddam IV\\Documents\\SaleaeMeasurings\\PSI25309\\PSI25309-1\\stage_I2C_in\\saleae_data.sal"

sal_file_opener(OUTPUT_PATH)
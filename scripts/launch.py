from saleae import Saleae
from sys import exit

s = Saleae(port=10430)

if not s.is_logic_running():
    s.launch_logic(timeout=60)

if s.is_logic_running():
    exit("Logic already running")

from saleae.automation import Manager
import logging
logging.getLogger('saleae').setLevel(logging.CRITICAL)

with Manager.connect(port=10430) as man:
    devices = man.get_devices()
    i = 0
    for d in devices:
        print(f"[{i}]: {d.device_id}")
    
    device_index = int(input("Choose a device: "))
    print(devices[device_index].device_id)
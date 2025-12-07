from saleae.automation import Manager
from saleae.automation import errors
import platform

class NotWindowsException(Exception):   pass

def sal_file_opener(man: Manager, output_folder: str):
    man.load_capture(output_folder)
    exit()

def sal_file_opener(output_folder: str):
    """
    Attempts to open a Saleae .sal file.
    1. Tries to connect to an already running Logic application.
    2. If that fails, launches a new instance.
    """
    
    if platform.system() != "Windows":
        raise NotWindowsException("This method needs windows and running logic app.")

    try:
        with Manager.connect(port=10430, connect_timeout_seconds=3) as man:
            man.load_capture(output_folder)
            print(f"Opened file in existing Logic instance: {output_folder}")
            return  
            
    except Exception as e:
        print(f"Could not connect to existing app. Attempting to launch new instance...")

    try: 
        with Manager.launch() as man:
            man.load_capture(output_folder)
            print(f"Launched new Logic instance and opened: {output_folder}")
            
            input("Press Enter to close the Logic application...")
            
    except RuntimeError as e:
        print(f"Failed to launch Logic app: {e}")
        raise


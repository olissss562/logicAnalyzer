import windows
import linux
import platform

if __name__ == "__main__":
    print("STARTING UP\n")
    if platform.system() == "Linux":
        linux.mainLinux()
    elif platform.system() == "Windows":
        windows.mainWindows()

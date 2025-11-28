from colorama import Fore, Style


def rainbow_print(text):
    RAINBOW_COLORS = [
        Fore.RED,
        Fore.YELLOW,
        Fore.GREEN,
        Fore.CYAN,
        Fore.BLUE,
        Fore.MAGENTA
    ]

    clr_index = 0

    for char in range(len(text)):
        print(RAINBOW_COLORS[clr_index] + text[char], end="")
        if clr_index == len(RAINBOW_COLORS) - 1: clr_index = 0
        else:
            clr_index += 1
    print(Style.RESET_ALL)
    



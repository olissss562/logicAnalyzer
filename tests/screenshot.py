import tkinter as tk
import mss
import mss.tools
import saleae.automation.manager as man
import sys
import os
import time

def get_user_confirmation(root):
    """
    Shows the control panel using the existing root window.
    Blocks until user clicks Start.
    """
    root.deiconify()
    root.title("Screenshot Tool")
    
    root.attributes('-fullscreen', False)
    root.attributes('-topmost', False)
    root.overrideredirect(False)
    
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    width, height = 350, 150
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")

    for widget in root.winfo_children():
        widget.destroy()

    instruction = tk.Label(root, text="1. Arrange your windows (Saleae, etc.)\n2. Click 'Start Selection' below\n3. Drag over the area you want to capture", justify="center", pady=10)
    instruction.pack()

    user_ready = False

    def on_start():
        nonlocal user_ready
        user_ready = True
        root.quit() 

    btn = tk.Button(root, text="Start Selection", command=on_start, bg="#4CAF50", fg="white", font=("Arial", 12, "bold"))
    btn.pack(pady=10, fill='x', padx=20)

    root.protocol("WM_DELETE_WINDOW", root.quit) 
    root.mainloop() 
    
    root.withdraw() 
    return user_ready

def select_area_on_screen(root):
    """
    Uses the root window to create a fullscreen selection overlay.
    """
    
    temp_preview_file = "temp_preview_for_selection.png"
    if os.path.exists(temp_preview_file):
        os.remove(temp_preview_file)

    
    time.sleep(0.2) 

    with mss.mss() as sct:
        monitor = sct.monitors[0] 
        sct_img = sct.grab(monitor)
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=temp_preview_file)

    
    root.deiconify()
    root.attributes('-fullscreen', True)
    root.attributes('-topmost', True)
    root.overrideredirect(True)
    root.geometry(f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}+0+0")
    
    for widget in root.winfo_children():
        widget.destroy()

    bg_img = tk.PhotoImage(file=temp_preview_file)
    
    canvas = tk.Canvas(root, highlightthickness=0, cursor="cross")
    canvas.pack(fill=tk.BOTH, expand=True)
    
    canvas.bg_image = bg_img 
    canvas.create_image(0, 0, image=bg_img, anchor="nw")

    start_x, start_y = None, None
    selected_monitor = None

    def on_press(event):
        nonlocal start_x, start_y
        start_x, start_y = event.x, event.y
        canvas.delete("selection_rect")
        canvas.create_rectangle(start_x, start_y, start_x, start_y, outline='red', width=3, tags="selection_rect")
        canvas.tag_raise("selection_rect")

    def on_drag(event):
        if start_x is None: return
        cur_x, cur_y = event.x, event.y
        canvas.coords("selection_rect", start_x, start_y, cur_x, cur_y)
        canvas.tag_raise("selection_rect")

    def on_release(event):
        nonlocal selected_monitor
        if start_x is None: return
        
        end_x, end_y = event.x, event.y
        
        left = min(start_x, end_x)
        top = min(start_y, end_y)
        width = abs(start_x - end_x)
        height = abs(start_y - end_y)

        if width > 10 and height > 10:
            selected_monitor = {
                "top": top,
                "left": left,
                "width": width,
                "height": height
            }
        
        root.quit() 

    canvas.bind("<ButtonPress-1>", on_press)
    canvas.bind("<B1-Motion>", on_drag)
    canvas.bind("<ButtonRelease-1>", on_release)
    root.bind('<Escape>', lambda e: root.quit())
    
    root.focus_force()
    
    root.mainloop() 
    
    root.withdraw()
    
    if os.path.exists(temp_preview_file):
        os.remove(temp_preview_file)

    return selected_monitor

def take_scrn(file: str, port: int, out: str):
    root = tk.Tk()
    root.withdraw()

    print("Attempting to connect to Saleae Logic Manager...")
    try:
        with man.Manager.connect(port=port) as mn:
            print(f"Connected. Loading capture file: {file}")
            mn.load_capture(file)
            
            print("Waiting for user preparation...")
            if not get_user_confirmation(root):
                print("Operation cancelled.")
                return

            print("Starting selection mode...")
            try:
                selected_monitor = select_area_on_screen(root)
            except KeyboardInterrupt: 
                raise "Screenshot canceled."

            if selected_monitor:
                print(f"Selection captured: {selected_monitor}")
                print("Taking final screenshot...")
                
                with mss.mss() as sct:
                    sct_img = sct.grab(selected_monitor)
                    mss.tools.to_png(sct_img.rgb, sct_img.size, output=out)
                    
                print(f"Saved to {os.path.abspath(out)}")
            else:
                print("Selection cancelled or invalid.")

    except man.ManagerError as e:
        print(f"Saleae Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        root.destroy()

if __name__ == "__main__":
    SALEAE_PORT = 10430
    CAPTURE_FILE_PATH = "/home/thabiganiga/Documents/SaleaeMeasurings/PSI25309/PSI25309-0/URSENSE_FLASH/saleae_data.sal"
    OUTPUT_FILE_NAME = "/home/thabiganiga/Documents/SaleaeMeasurings/PSI25309/PSI25309-0/URSENSE_FLASH/screenshot.jpg"   
    take_scrn(port=SALEAE_PORT, file=CAPTURE_FILE_PATH, out=OUTPUT_FILE_NAME)
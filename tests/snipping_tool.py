import tkinter as tk
from tkinter import filedialog, messagebox
import mss
import mss.tools
from PIL import Image, ImageTk
import datetime
import os

class SnippingTool:
    def __init__(self, master):
        self.master = master
        self.master.title("Python Snipping Tool")
        self.master.geometry("300x100")
        
        # UI Elements
        self.snip_btn = tk.Button(self.master, text="New Snip", width=20, command=self.create_screen_canvas)
        self.snip_btn.pack(pady=20)
        
        self.instruction_label = tk.Label(self.master, text="Press 'New Snip' and drag mouse to capture.")
        self.instruction_label.pack()

        # State variables
        self.start_x = None
        self.start_y = None
        self.rect = None
        self.snip_window = None
        self.canvas = None

    def create_screen_canvas(self):
        """ Creates a full-screen semi-transparent window for selection """
        self.master.withdraw() # Hide the main window
        
        self.snip_window = tk.Toplevel()
        self.snip_window.attributes("-fullscreen", True)
        self.snip_window.attributes("-topmost", True)
        self.snip_window.attributes("-alpha", 0.3) # Transparency level
        self.snip_window.configure(bg='black')
        
        # Create a canvas that covers the whole screen
        self.canvas = tk.Canvas(self.snip_window, cursor="cross", bg="grey11")
        self.canvas.pack(fill="both", expand=True)

        # Bind mouse events
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_move_press)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)
        
        # Escape to cancel
        self.snip_window.bind("<Escape>", self.exit_snip)

    def on_button_press(self, event):
        """ Save starting coordinates """
        self.start_x = event.x
        self.start_y = event.y
        # Create a rectangle (initially empty)
        self.rect = self.canvas.create_rectangle(self.start_x, self.start_y, self.start_x, self.start_y, outline='red', width=2)

    def on_move_press(self, event):
        """ Update the rectangle as the mouse moves """
        cur_x, cur_y = (event.x, event.y)
        self.canvas.coords(self.rect, self.start_x, self.start_y, cur_x, cur_y)

    def on_button_release(self, event):
        """ Calculate coordinates and take the screenshot """
        end_x, end_y = (event.x, event.y)
        
        # Destroy the overlay window immediately so it's not in the screenshot
        self.snip_window.destroy()
        self.master.update() # Process pending events to ensure window is gone

        # Calculate standard coordinates (handle dragging backwards)
        left = min(self.start_x, end_x)
        top = min(self.start_y, end_y)
        width = abs(end_x - self.start_x)
        height = abs(end_y - self.start_y)

        if width > 0 and height > 0:
            self.take_screenshot(left, top, width, height)
        else:
            self.master.deiconify() # Bring back main window if click was empty

    def take_screenshot(self, left, top, width, height):
        """ Uses MSS to take the screenshot of the defined area """
        with mss.mss() as sct:
            # The monitor dict must be integers. 
            # This fixes your specific error: we construct the dict manually.
            monitor = {"top": int(top), "left": int(left), "width": int(width), "height": int(height)}
            
            try:
                sct_img = sct.grab(monitor)
                
                # Convert to PIL Image
                img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                
                # Generate filename
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                filename = f"screenshot_{timestamp}.png"
                
                # Ask user where to save (optional, can be removed to auto-save)
                filepath = filedialog.asksaveasfilename(
                    defaultextension=".png",
                    initialfile=filename,
                    title="Save Screenshot",
                    filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
                )
                
                if filepath:
                    img.save(filepath)
                    messagebox.showinfo("Success", f"Screenshot saved to:\n{filepath}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to take screenshot: {e}")
            finally:
                self.master.deiconify() # Bring back the main window

    def exit_snip(self, event):
        self.snip_window.destroy()
        self.master.deiconify()

if __name__ == "__main__":
    root = tk.Tk()
    app = SnippingTool(root)
    root.mainloop()
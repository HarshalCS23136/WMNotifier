import tkinter as tk

class IndicatorOverlay:
    def __init__(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.configure(bg='gray')
        
        self.root.attributes("-toolwindow", True)

        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        
        self.base_size = 20
        self.expanded_width = 80
        self.x_pos = self.screen_width - self.base_size - 20
        self.y_pos = 20
        
        self.root.geometry(f'{self.base_size}x{self.base_size}+{self.x_pos}+{self.y_pos}')
        
        self.canvas = tk.Canvas(self.root, width=self.base_size, height=self.base_size, bg='black', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        
        self.root.wm_attributes("-transparentcolor", "black")

        self.dot = self.canvas.create_oval(2, 2, self.base_size-2, self.base_size-2, fill='gray', outline='')

        self.canvas.bind('<Button-1>', self.on_click)

        self.state = {'camera': False, 'microphone': False}
        self.expanded = False
        self.auto_close_id = None

    def update_state(self, new_state):
        self.state = new_state
        self.color_dot()

    def color_dot(self):
        if self.state['camera'] and self.state['microphone']:
            color = '#800080'
        elif self.state['camera']:
            color = '#0000FF'
        elif self.state['microphone']:
            color = '#00FF00'
        else:
            color = '#808080'
            
        self.canvas.itemconfig(self.dot, fill=color)
        
        if self.expanded:
            self.draw_icons()

    def on_click(self, event):
        if not self.expanded:
            self.expand()
        else:
            self.contract()
            
    def expand(self):
        self.expanded = True
        new_x = self.screen_width - self.expanded_width - 20
        self.root.geometry(f'{self.expanded_width}x{self.base_size}+{new_x}+{self.y_pos}')
        self.canvas.config(width=self.expanded_width)
        
        self.canvas.coords(self.dot, 2, 2, self.expanded_width-2, self.base_size-2)
        
        self.draw_icons()
        
        if self.auto_close_id:
            self.root.after_cancel(self.auto_close_id)
        self.auto_close_id = self.root.after(3000, self.contract)

    def draw_icons(self):
        self.canvas.delete("icon")
        
        txt = ""
        if self.state['camera']: txt += "Cam "
        if self.state['microphone']: txt += "Mic"
        if not txt: txt = "Idle"
            
        self.canvas.create_text(self.expanded_width//2, self.base_size//2, text=txt, fill='white', tags="icon", font=('Arial', 9, 'bold'))


    def contract(self):
        self.expanded = False
        self.root.geometry(f'{self.base_size}x{self.base_size}+{self.x_pos}+{self.y_pos}')
        self.canvas.config(width=self.base_size)
        self.canvas.coords(self.dot, 2, 2, self.base_size-2, self.base_size-2)
        self.canvas.delete("icon")

    def run(self):
        self.root.mainloop()

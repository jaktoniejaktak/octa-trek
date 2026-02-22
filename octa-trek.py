import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# Mock structure to simulate an Octatrack bank
bank_data = {
    "patterns": [
        {
            "name": f"Pattern {i+1}",
            "scenes": [
                {
                    "track_volumes": [100]*8,
                    "track_mutes": [False]*8,
                    "track_fx": ["Off"]*8,
                    "track_lfo": ["Off"]*8
                } for _ in range(16)
            ]
        } for i in range(8)
    ]
}

class OctatrackBankEditor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Octatrack Bank Editor")
        self.geometry("1000x700")

        self.current_pattern = 0
        self.current_scene = 0

        self.create_widgets()
        self.load_scene()

    def create_widgets(self):
        # Pattern selector
        pattern_frame = tk.Frame(self)
        pattern_frame.pack(pady=5)
        tk.Label(pattern_frame, text="Pattern:").pack(side=tk.LEFT)
        self.pattern_var = tk.IntVar(value=0)
        self.pattern_spin = tk.Spinbox(pattern_frame, from_=0, to=len(bank_data["patterns"])-1,
                                       textvariable=self.pattern_var, command=self.load_scene, width=5)
        self.pattern_spin.pack(side=tk.LEFT, padx=5)

        # Scene selector
        tk.Label(pattern_frame, text="Scene:").pack(side=tk.LEFT, padx=10)
        self.scene_var = tk.IntVar(value=0)
        self.scene_spin = tk.Spinbox(pattern_frame, from_=0, to=15, textvariable=self.scene_var,
                                     command=self.load_scene, width=5)
        self.scene_spin.pack(side=tk.LEFT, padx=5)

        # Track table (Treeview)
        columns = [f"T{i+1}" for i in range(8)]
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=6)
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.pack(pady=10)

        # Track parameters frame
        params_frame = tk.Frame(self)
        params_frame.pack(pady=10)

        self.vol_entries = []
        self.mute_vars = []
        self.fx_vars = []
        self.lfo_vars = []

        for i in range(8):
            track_frame = tk.Frame(params_frame, bd=1, relief=tk.RIDGE)
            track_frame.grid(row=0, column=i, padx=5, pady=5)

            tk.Label(track_frame, text=f"Track {i+1}").pack()

            tk.Label(track_frame, text="Vol").pack()
            vol_entry = tk.Entry(track_frame, width=5)
            vol_entry.pack()
            self.vol_entries.append(vol_entry)

            mute_var = tk.BooleanVar()
            tk.Checkbutton(track_frame, text="Mute", variable=mute_var).pack()
            self.mute_vars.append(mute_var)

            tk.Label(track_frame, text="FX").pack()
            fx_var = tk.StringVar()
            fx_menu = ttk.Combobox(track_frame, textvariable=fx_var, values=["Off","Reverb","Delay","Chorus"], width=6)
            fx_menu.pack()
            self.fx_vars.append(fx_var)

            tk.Label(track_frame, text="LFO").pack()
            lfo_var = tk.StringVar()
            lfo_menu = ttk.Combobox(track_frame, textvariable=lfo_var, values=["Off","LFO1","LFO2"], width=6)
            lfo_menu.pack()
            self.lfo_vars.append(lfo_var)

        # Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="Load Bank (.work)", command=self.load_bank_file).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Save Bank (JSON)", command=self.save_bank_json).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Update Scene", command=self.update_scene).pack(side=tk.LEFT, padx=5)

    def load_scene(self):
        pattern_index = self.pattern_var.get()
        scene_index = self.scene_var.get()
        self.current_pattern = pattern_index
        self.current_scene = scene_index

        scene = bank_data["patterns"][pattern_index]["scenes"][scene_index]

        for i in range(8):
            self.vol_entries[i].delete(0, tk.END)
            self.vol_entries[i].insert(0, scene["track_volumes"][i])
            self.mute_vars[i].set(scene["track_mutes"][i])
            self.fx_vars[i].set(scene["track_fx"][i])
            self.lfo_vars[i].set(scene["track_lfo"][i])

    def update_scene(self):
        scene = bank_data["patterns"][self.current_pattern]["scenes"][self.current_scene]
        for i in range(8):
            try:
                vol = int(self.vol_entries[i].get())
                if not 0 <= vol <= 127:
                    raise ValueError
                scene["track_volumes"][i] = vol
            except ValueError:
                messagebox.showerror("Error", f"Invalid volume for Track {i+1}")
                return
            scene["track_mutes"][i] = self.mute_vars[i].get()
            scene["track_fx"][i] = self.fx_vars[i].get()
            scene["track_lfo"][i] = self.lfo_vars[i].get()
        messagebox.showinfo("Success", f"Scene {self.current_scene} updated!")

    def load_bank_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Bank files","*.work")])
        if file_path:
            # For demo: load JSON-like structure from .work (simulate reading bank.work)
            try:
                with open(file_path, "r") as f:
                    global bank_data
                    bank_data = json.load(f)
                self.load_scene()
                messagebox.showinfo("Loaded", f"Bank loaded from {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load bank: {e}")

    def save_bank_json(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".json",
                                                 filetypes=[("JSON files","*.json")])
        if file_path:
            with open(file_path, "w") as f:
                json.dump(bank_data, f, indent=2)
            messagebox.showinfo("Saved", f"Bank saved to {file_path}")

if __name__ == "__main__":
    app = OctatrackBankEditor()
    app.mainloop()

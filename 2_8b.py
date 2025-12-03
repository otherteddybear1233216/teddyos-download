import tkinter as tk
import shlex, time, threading, random

# --- Virtual filesystem ---
class VFS:
    def __init__(self):
        self.fs = {"/": {"type":"dir","children":{}}}
        self.cwd = "/"
        self.mkfile("/readme.txt","Welcome to TeddyOS!")

    def resolve(self,path):
        if path.startswith("/"):
            parts = [p for p in path.split("/") if p]
        else:
            parts = [p for p in (self.cwd + "/" + path).split("/") if p]
        resolved = []
        for p in parts:
            if p == ".": continue
            elif p == "..":
                if resolved: resolved.pop()
            else: resolved.append(p)
        return "/" + "/".join(resolved)

    def get(self,path):
        path = self.resolve(path)
        parts = [p for p in path.split("/") if p]
        node = self.fs["/"]
        for p in parts:
            if node["type"]!="dir" or p not in node["children"]: return None
            node = node["children"][p]
        return node

    def mkdir(self,path):
        path = self.resolve(path)
        parent = "/".join(path.split("/")[:-1]) or "/"
        name = path.split("/")[-1]
        pnode = self.get(parent)
        if not pnode or pnode["type"]!="dir": return "Invalid parent"
        pnode["children"][name]={"type":"dir","children":{}}
        return f"Created directory {path}"

    def mkfile(self,path,content=""):
        path = self.resolve(path)
        parent = "/".join(path.split("/")[:-1]) or "/"
        name = path.split("/")[-1]
        pnode = self.get(parent)
        if not pnode or pnode["type"]!="dir": return "Invalid parent"
        pnode["children"][name]={"type":"file","content":content}
        return f"Created file {path}"

    def ls(self,path=None):
        path = self.resolve(path) if path else self.cwd
        node = self.get(path)
        if not node or node["type"]!="dir": return "No such directory"
        return "  ".join([k+("/" if v["type"]=="dir" else "") for k,v in node["children"].items()]) or "(empty)"

    def cat(self,path):
        node = self.get(path)
        if not node or node["type"]!="file": return "No such file"
        return node["content"]

    def write(self,path,text):
        node = self.get(path)
        if not node or node["type"]!="file": return "No such file"
        node["content"]=text
        return f"Wrote to {path}"

    def rm(self,path):
        path = self.resolve(path)
        parent = "/".join(path.split("/")[:-1]) or "/"
        name = path.split("/")[-1]
        pnode = self.get(parent)
        if not pnode or pnode["type"]!="dir": return "Invalid parent"
        if name not in pnode["children"]: return "Not found"
        del pnode["children"][name]
        return f"Removed {path}"

    def cd(self,path):
        node = self.get(path)
        if not node or node["type"]!="dir": return "No such directory"
        self.cwd = self.resolve(path)
        return ""

    def pwd(self): return self.cwd

# --- Shell logic ---
class TeddyShell:
    def __init__(self, vfs):
        self.vfs = vfs

    def run(self,line):
        try:
            tokens = shlex.split(line)
        except Exception:
            return "Parse error"
        if not tokens:
            return ""
        cmd,args = tokens[0],tokens[1:]

        # Core commands
        if cmd=="help": return "Commands: help, ls, cat, write, mkfile, mkdir, rm, cd, pwd, echo, time, clear, banner, box, glitch, melt, exit"
        if cmd=="ls": return self.vfs.ls(args[0]) if args else self.vfs.ls()
        if cmd=="cat": return self.vfs.cat(args[0]) if args else "Usage: cat <file>"
        if cmd=="write": return self.vfs.write(args[0]," ".join(args[1:])) if len(args)>=2 else "Usage: write <file> <text>"
        if cmd=="mkfile": return self.vfs.mkfile(args[0]," ".join(args[1:])) if args else "Usage: mkfile <path> [text]"
        if cmd=="mkdir": return self.vfs.mkdir(args[0]) if args else "Usage: mkdir <path>"
        if cmd=="rm": return self.vfs.rm(args[0]) if args else "Usage: rm <path>"
        if cmd=="cd": return self.vfs.cd(args[0]) if args else "Usage: cd <path>"
        if cmd=="pwd": return self.vfs.pwd()
        if cmd=="echo": return " ".join(args)
        if cmd=="time": return time.strftime("%Y-%m-%d %H:%M:%S")

        # Visual/effects — handled by console for animation
        if cmd=="clear": return "__CLEAR__"
        if cmd=="banner": return ("__BANNER__", " ".join(args) if args else "TeddyOS")
        if cmd=="box": return ("__BOX__", " ".join(args) if args else "Hello")
        if cmd=="glitch": return ("__GLITCH__", " ".join(args) if args else "GLITCH")
        if cmd=="melt": return ("__MELT__", " ".join(args) if args else "MELT")

        if cmd=="exit": return "exit"
        return f"Unknown command: {cmd}"

# --- Tkinter console emulator ---
class TeddyConsole(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("TeddyOS Console Emulator")

        # Fullscreen immersive startup
        self.state('zoomed')
        self.attributes('-fullscreen', True)
        self.bind("<Escape>", lambda e: self.attributes("-fullscreen", False))

        # Boot screen
        self.boot_screen()

        # Shell + VFS
        self.shell = TeddyShell(VFS())

        # Text console (no scrollbar), hidden mouse cursor
        self.text = tk.Text(
            self, bg="black", fg="white", insertbackground="white",
            font=("Consolas",12), wrap="word", cursor="none"
        )
        # We'll pack this after boot finishes

        # Input handling
        self.text.bind("<Return>",self.on_enter)
        self.text.bind("<BackSpace>",self.on_backspace)
        self.text.bind("<Key>",self.on_key)

        self.cmd_buffer=""

    # ----- Boot screen -----
    def boot_screen(self):
        self.boot = tk.Frame(self, bg="black")
        self.boot.pack(fill=tk.BOTH, expand=True)

        def add_line(s, color="white"):
            lbl = tk.Label(self.boot, text=s, fg=color, bg="black", font=("Consolas", 14))
            lbl.pack(anchor="w")

        # MS-DOS style boot banner
        add_line("TeddyOS 2.8 beta", "#00ffc8")
        add_line("Copyright (C) 2025 Teddy Inc.")
        add_line("")
        add_line("Memory test: OK", "#9e9e9e")
        add_line("Devices: CON, PRN, AUX, NUL", "#9e9e9e")
        add_line("")
        add_line("Loading shell...", "#9e9e9e")
        add_line("")
        add_line("Please wait...", "#ffdd57")

        # Continue on keypress or after timeout
        self.boot.bind("<Key>", lambda e: self.finish_boot())
        self.after(10000, self.finish_boot)

    def finish_boot(self):
        if hasattr(self, "boot"):
            self.boot.destroy()
            del self.boot
        # Show console
        self.text.pack(fill=tk.BOTH, expand=True)
        self.text.focus_set()
        self.prompt()

    # ----- Console utilities -----
    def prompt(self):
        cwd=self.shell.vfs.cwd
        self.text.insert(tk.END,f"\nteddy@os:{cwd}$ ")
        self.text.see(tk.END)

    def write_line(self, s):
        self.text.insert(tk.END, "\n" + s)
        self.text.see(tk.END)

    def clear_console(self):
        self.text.delete("1.0", tk.END)

    # ----- Effects -----
    def boxed_text(self, text, border="single"):
        lines = text.splitlines() or [text]
        width = max(len(line) for line in lines)
        if border == "double":
            tl, tr, h, v = "╔", "╗", "═", "║"
            bl, br = "╚", "╝"
        else:
            tl, tr, h, v = "┌", "┐", "─", "│"
            bl, br = "└", "┘"
        top = tl + h*(width+2) + tr
        bottom = bl + h*(width+2) + br
        body = "\n".join([f"{v} " + line.ljust(width) + f" {v}" for line in lines])
        return f"{top}\n{body}\n{bottom}"

    def glitch_text(self, text, iterations=6, jitter=0.18):
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()[]{}<>/?\\|"
        frames = []
        for _ in range(iterations):
            glitched = "".join(random.choice(alphabet) if random.random() < jitter else ch for ch in text)
            frames.append(glitched)
        return "\n".join(frames + [text])

    def melt_effect(self, text):
        def run():
            s = list(text)
            for _ in range(len(s)):
                i = random.randrange(len(s))
                s[i] = " "
                self.write_line("".join(s))
                time.sleep(0.05)
            self.write_line(text)
        threading.Thread(target=run, daemon=True).start()

    # ----- Input handling -----
    def on_enter(self,event):
        line=self.cmd_buffer.strip()
        self.cmd_buffer=""
        result=self.shell.run(line)

        # Handle control signals and effects
        if result=="exit":
            self.quit()
            return "break"
        if result=="__CLEAR__":
            self.clear_console()
            self.prompt()
            return "break"
        if isinstance(result, tuple):
            kind, payload = result
            if kind == "__BANNER__":
                self.write_line(self.boxed_text(payload, border="double"))
            elif kind == "__BOX__":
                self.write_line(self.boxed_text(payload))
            elif kind == "__GLITCH__":
                self.write_line(self.glitch_text(payload))
            elif kind == "__MELT__":
                self.melt_effect(payload)
            self.prompt()
            return "break"

        # Normal output
        if result:
            self.write_line(result)
        self.prompt()
        return "break"

    def on_backspace(self,event):
        if len(self.cmd_buffer)>0:
            self.cmd_buffer=self.cmd_buffer[:-1]
            return None
        else:
            # protect prompt
            return "break"

    def on_key(self,event):
        if event.keysym in ("Return","BackSpace"):
            return None
        if len(event.char)==1:
            self.cmd_buffer+=event.char
        # Let Text render the character
        return None

if __name__=="__main__":
    TeddyConsole().mainloop()

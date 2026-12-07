import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path
from datetime import datetime
import shutil
import os

APP_TITLE = "VFS Simulator - Virtual File System"
ROOT_DIR = Path(__file__).resolve().parent / "VirtualDisk"

# warna tema: soft pink + raspberry
BG = "#fce4ec"
PANEL = "#fff5f8"
GOLD = "#b5195b"
TEXT = "#5a2a3c"
MUTED = "#a06b7f"
SELECT = "#f8bbd0"


class VFSSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("920x600")
        self.root.minsize(760, 480)
        self.root.configure(bg=BG)
        self.apply_theme()
        ROOT_DIR.mkdir(exist_ok=True)
        self.current_dir = ROOT_DIR
        self.search_results = None

        self.build_ui()
        self.refresh_view()

    def apply_theme(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=BG, foreground=TEXT, fieldbackground=PANEL)
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("Title.TLabel", foreground=GOLD)
        style.configure("Muted.TLabel", foreground=MUTED)
        style.configure("Path.TLabel", foreground=GOLD)
        style.configure("TButton", background=PANEL, foreground=GOLD,
                        bordercolor=GOLD, lightcolor=PANEL, darkcolor=PANEL,
                        focusthickness=0, padding=(10, 5))
        style.map("TButton",
                  background=[("active", GOLD), ("pressed", GOLD)],
                  foreground=[("active", "#ffffff"), ("pressed", "#ffffff")])
        style.configure("Treeview", background=PANEL, foreground=TEXT,
                        fieldbackground=PANEL, rowheight=26, borderwidth=0)
        style.configure("Treeview.Heading", background=BG, foreground=GOLD,
                        relief="flat", font=("Arial", 10, "bold"))
        style.map("Treeview",
                  background=[("selected", SELECT)],
                  foreground=[("selected", GOLD)])
        style.map("Treeview.Heading", background=[("active", PANEL)])
        style.configure("Vertical.TScrollbar", background=PANEL, troughcolor=BG,
                        bordercolor=BG, arrowcolor=GOLD)

    def build_ui(self):
        header = ttk.Frame(self.root, padding=12)
        header.pack(fill="x")
        ttk.Label(header, text="VFS SIMULATOR", font=("Arial", 19, "bold"),
                  style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Simulasi pengelolaan file dan folder pada virtual disk",
                  font=("Arial", 10), style="Muted.TLabel").pack(anchor="w", pady=(3, 0))

        toolbar = ttk.Frame(self.root, padding=(12, 4))
        toolbar.pack(fill="x")
        actions = [
            ("Folder Baru", self.create_folder),
            ("File Baru", self.create_file),
            ("Buka / Edit", self.open_file),
            ("Ubah Nama", self.rename_item),
            ("Hapus", self.delete_item),
            ("Cari", self.search_file),
            ("Beranda", self.go_home),
        ]
        for label, command in actions:
            ttk.Button(toolbar, text=label, command=command).pack(side="left", padx=3, pady=4)

        path_frame = ttk.Frame(self.root, padding=(12, 5))
        path_frame.pack(fill="x")
        ttk.Label(path_frame, text="Lokasi:").pack(side="left")
        self.path_var = tk.StringVar()
        ttk.Label(path_frame, textvariable=self.path_var, style="Path.TLabel").pack(side="left", padx=6)

        main = ttk.Frame(self.root, padding=(12, 4))
        main.pack(fill="both", expand=True)
        columns = ("type", "size", "modified")
        self.tree = ttk.Treeview(main, columns=columns, show="tree headings", selectmode="browse")
        self.tree.heading("#0", text="Nama")
        self.tree.heading("type", text="Jenis")
        self.tree.heading("size", text="Ukuran")
        self.tree.heading("modified", text="Terakhir Diubah")
        self.tree.column("#0", width=360)
        self.tree.column("type", width=100, anchor="center")
        self.tree.column("size", width=110, anchor="e")
        self.tree.column("modified", width=180, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(main, orient="vertical", command=self.tree.yview)
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.bind("<Double-1>", self.open_selected)

        footer = ttk.Frame(self.root, padding=10)
        footer.pack(fill="x")
        self.status_var = tk.StringVar(value="Siap.")
        ttk.Label(footer, textvariable=self.status_var).pack(side="left")
        ttk.Label(footer, text="Virtual disk tersimpan di folder VirtualDisk",
                  style="Muted.TLabel").pack(side="right")

    def relative_path(self, path):
        try:
            rel = path.relative_to(ROOT_DIR)
            return "/" if str(rel) == "." else "/" + str(rel).replace(os.sep, "/")
        except ValueError:
            return "/"

    def refresh_view(self):
        self.search_results = None
        self.tree.delete(*self.tree.get_children())
        self.path_var.set(self.relative_path(self.current_dir))
        try:
            items = sorted(self.current_dir.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
            for item in items:
                kind = "Folder" if item.is_dir() else "File"
                size = "-" if item.is_dir() else f"{item.stat().st_size} byte"
                modified = item.stat().st_mtime
                modified_text = datetime.fromtimestamp(modified).strftime("%d-%m-%Y %H:%M")
                self.tree.insert("", "end", iid=str(item), text=item.name,
                                 values=(kind, size, modified_text))
            self.status_var.set(f"{len(items)} item ditemukan.")
        except OSError as error:
            messagebox.showerror("Kesalahan", str(error))

    def selected_path(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Pilih Item", "Pilih file atau folder terlebih dahulu.")
            return None
        return Path(selected[0])

    def create_folder(self):
        name = simpledialog.askstring("Folder Baru", "Masukkan nama folder:")
        if not name:
            return
        target = self.current_dir / name.strip()
        if target.exists():
            messagebox.showerror("Gagal", "Nama tersebut sudah digunakan.")
            return
        try:
            target.mkdir()
            self.refresh_view()
        except OSError as error:
            messagebox.showerror("Gagal membuat folder", str(error))

    def create_file(self):
        name = simpledialog.askstring("File Baru", "Masukkan nama file (contoh: catatan.txt):")
        if not name:
            return
        name = name.strip()
        if not Path(name).suffix:
            name += ".txt"
        target = self.current_dir / name
        if target.exists():
            messagebox.showerror("Gagal", "Nama tersebut sudah digunakan.")
            return
        try:
            target.write_text("", encoding="utf-8")
            self.refresh_view()
        except OSError as error:
            messagebox.showerror("Gagal membuat file", str(error))

    def open_file(self):
        path = self.selected_path()
        if path is None:
            return
        if path.is_dir():
            self.current_dir = path
            self.refresh_view()
            return
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            messagebox.showerror("Tidak dapat dibuka", "File bukan file teks UTF-8.")
            return
        except OSError as error:
            messagebox.showerror("Gagal membuka file", str(error))
            return

        editor = tk.Toplevel(self.root)
        editor.title(f"Edit: {path.name}")
        editor.geometry("650x450")
        editor.transient(self.root)
        editor.configure(bg=BG)
        text = tk.Text(editor, wrap="word", font=("Consolas", 11), bg=PANEL, fg=TEXT,
                       insertbackground=GOLD, selectbackground=SELECT, relief="flat")
        text.pack(fill="both", expand=True, padx=10, pady=10)
        text.insert("1.0", content)

        def save():
            try:
                path.write_text(text.get("1.0", "end-1c"), encoding="utf-8")
                self.refresh_view()
                messagebox.showinfo("Tersimpan", "Isi file berhasil disimpan.")
                editor.destroy()
            except OSError as error:
                messagebox.showerror("Gagal menyimpan", str(error))

        ttk.Button(editor, text="Simpan", command=save).pack(pady=(0, 10))

    def open_selected(self, _event=None):
        path = self.selected_path()
        if path is None:
            return
        if path.is_dir():
            self.current_dir = path
            self.refresh_view()
        else:
            self.open_file()

    def rename_item(self):
        path = self.selected_path()
        if path is None:
            return
        new_name = simpledialog.askstring("Ubah Nama", "Masukkan nama baru:", initialvalue=path.name)
        if not new_name or new_name.strip() == path.name:
            return
        target = path.with_name(new_name.strip())
        if target.exists():
            messagebox.showerror("Gagal", "Nama tersebut sudah digunakan.")
            return
        try:
            path.rename(target)
            self.refresh_view()
        except OSError as error:
            messagebox.showerror("Gagal mengubah nama", str(error))

    def delete_item(self):
        path = self.selected_path()
        if path is None:
            return
        if not messagebox.askyesno("Konfirmasi", f"Yakin ingin menghapus '{path.name}'?"):
            return
        try:
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
            self.refresh_view()
        except OSError as error:
            messagebox.showerror("Gagal menghapus", str(error))

    def search_file(self):
        keyword = simpledialog.askstring("Cari File", "Masukkan nama atau kata kunci:")
        if not keyword:
            return
        self.tree.delete(*self.tree.get_children())
        matches = [p for p in ROOT_DIR.rglob("*") if keyword.lower() in p.name.lower()]
        for item in matches:
            kind = "Folder" if item.is_dir() else "File"
            size = "-" if item.is_dir() else f"{item.stat().st_size} byte"
            self.tree.insert("", "end", iid=str(item), text=str(item.relative_to(ROOT_DIR)),
                             values=(kind, size, ""))
        self.search_results = matches
        self.path_var.set("Hasil pencarian")
        self.status_var.set(f"{len(matches)} hasil untuk '{keyword}'.")
        if not matches:
            messagebox.showinfo("Pencarian", "Tidak ada item yang cocok.")

    def go_home(self):
        self.current_dir = ROOT_DIR
        self.refresh_view()


if __name__ == "__main__":
    root = tk.Tk()
    app = VFSSimulator(root)
    root.mainloop()

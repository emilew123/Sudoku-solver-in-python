import tkinter as tk
from tkinter import messagebox, filedialog
import sudoku_solver  # Logic kodun
import api_solver    # API kodun

# --- RENK PALETİ (DARK MODE) ---
COLOR_BG = "#2E2E2E"       # Arka plan (Koyu Gri)
COLOR_CELL_BG = "#333333"  # Kutu içi
COLOR_TEXT_INPUT = "#FFFFFF" # Kullanıcı yazısı (Beyaz)
COLOR_TEXT_SOLVED = "#00FF00" # Çözülen sayı (Parlak Yeşil)
COLOR_ERROR = "#FF5252"    # Hata rengi (Kırmızı)

class SudokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku SAT Solver | KTU SE Project")
        
        # Pencere Boyutu
        self.root.geometry("600x750")
        self.root.configure(bg=COLOR_BG)

        self.cells = [[None for _ in range(9)] for _ in range(9)]
        self.original_input = [[0 for _ in range(9)] for _ in range(9)]

        # --- ARAYÜZ BİLEŞENLERİ ---
        self.create_header()
        self.create_grid()
        self.create_buttons()
        self.create_status_bar()

    def create_header(self):
        title = tk.Label(self.root, text="SUDOKU SAT SOLVER", font=("Helvetica", 24, "bold"),
                         bg=COLOR_BG, fg="#4FC3F7") 
        title.pack(pady=20)

    def create_grid(self):
        grid_frame = tk.Frame(self.root, bg=COLOR_BG)
        grid_frame.pack()

        # Sadece sayı girilmesini sağlayan kontrol
        vcmd = (self.root.register(self.validate_input), '%P')

        for r in range(9):
            for c in range(9):
                # --- KLASİK GÖRÜNÜM ---
                entry = tk.Entry(grid_frame, width=2, font=('Courier New', 22, 'bold'),
                                 justify='center', bg=COLOR_CELL_BG, fg=COLOR_TEXT_INPUT,
                                 insertbackground='white', # İmleç rengi
                                 bd=2, relief="sunken",  
                                 validate="key", validatecommand=vcmd)
                
                # 3x3 Blok Ayırıcıları
                pady = (1, 10) if (r + 1) % 3 == 0 and r != 8 else (1, 1)
                padx = (1, 10) if (c + 1) % 3 == 0 and c != 8 else (1, 1)
                
                entry.grid(row=r, column=c, padx=padx, pady=pady, ipady=5)
                self.cells[r][c] = entry

    def create_buttons(self):
        btn_frame = tk.Frame(self.root, bg=COLOR_BG, pady=25)
        btn_frame.pack()

        def make_btn(text, cmd, bg_color):
            # Buton yazıları SİYAH
            return tk.Button(btn_frame, text=text, command=cmd, 
                             bg=bg_color, fg="black", 
                             font=('Arial', 13, 'bold'), 
                             padx=10, pady=5)

        self.btn_load = make_btn("📷 Resim Yükle", self.load_image_action, "#64B5F6") # Mavi
        self.btn_load.pack(side=tk.LEFT, padx=10)

        self.btn_solve = make_btn("✅ ÇÖZ", self.solve_action, "#81C784") # Yeşil
        self.btn_solve.pack(side=tk.LEFT, padx=10)

        self.btn_clear = make_btn("🗑️ Temizle", self.clear_grid, "#E57373") # Kırmızı
        self.btn_clear.pack(side=tk.LEFT, padx=10)

    def create_status_bar(self):
        self.status_var = tk.StringVar()
        self.status_var.set("Hazır - Bekleniyor...")
        status = tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, anchor=tk.W,
                          bg="#222222", fg="#AAAAAA", font=('Arial', 11), pady=8, padx=10)
        status.pack(side=tk.BOTTOM, fill=tk.X)

    def validate_input(self, val):
        return val.isdigit() and len(val) <= 1 or val == ""

    def update_status(self, message):
        self.status_var.set(message)
        self.root.update_idletasks()

    # --- AKSİYONLAR ---
    def load_image_action(self):
        self.update_status("API: Resim seçiliyor...")
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg")])
        
        if file_path:
            self.update_status("API: Google Gemini Sunucularına Bağlanılıyor...")
            matrix = api_solver.get_sudoku_from_image(file_path)
            
            if matrix:
                self.update_gui_from_matrix(matrix, is_solution=False)
                self.update_status("API: Resim başarıyla okundu.")
            else:
                messagebox.showerror("Hata", "API yanıt vermedi (Kütüphane eksik olabilir).")
                self.update_status("Hata: API başarısız.")
        else:
            self.update_status("İptal edildi.")

    def solve_action(self):
        input_matrix = self.get_matrix_from_gui()
        
        if self.check_errors(input_matrix):
            self.update_status("HATA: Çakışan sayılar var! Kırmızı kutuları düzeltin.")
            return

        self.update_status("Hesaplanıyor... (SAT Solver)")
        self.original_input = [row[:] for row in input_matrix]

        try:
            solution = sudoku_solver.solve_sudoku_logic(input_matrix)
            if solution:
                self.update_gui_from_matrix(solution, is_solution=True)
                self.update_status("BAŞARILI: Çözüm Bulundu!")
            else:
                self.update_status("SONUÇ: Çözüm Yok (UNSAT)")
                messagebox.showerror("UNSAT", "Bu Sudoku matematiksel olarak imkansız.")
        except Exception as e:
            self.update_status(f"Kritik Hata: {str(e)}")

    def check_errors(self, matrix):
        error_found = False
        # Renkleri sıfırla
        for r in range(9):
            for c in range(9):
                self.cells[r][c].config(bg=COLOR_CELL_BG)

        for r in range(9):
            row_nums = [n for n in matrix[r] if n != 0]
            if len(row_nums) != len(set(row_nums)):
                error_found = True
                for c in range(9):
                    self.cells[r][c].config(bg=COLOR_ERROR)
        return error_found

    def get_matrix_from_gui(self):
        matrix = []
        for r in range(9):
            row = []
            for c in range(9):
                val = self.cells[r][c].get()
                row.append(int(val) if val.isdigit() else 0)
            matrix.append(row)
        return matrix

    def update_gui_from_matrix(self, matrix, is_solution=False):
        for r in range(9):
            for c in range(9):
                val = matrix[r][c]
                cell = self.cells[r][c]
                
                if is_solution:
                    original_val = self.original_input[r][c]
                    if original_val == 0 and val != 0:
                        cell.delete(0, tk.END)
                        cell.insert(0, str(val))
                        cell.config(fg=COLOR_TEXT_SOLVED) # YEŞİL
                else:
                    cell.delete(0, tk.END)
                    if val != 0:
                        cell.insert(0, str(val))
                    cell.config(fg=COLOR_TEXT_INPUT, bg=COLOR_CELL_BG) # BEYAZ

    def clear_grid(self):
        self.update_status("Temizlendi.")
        for r in range(9):
            for c in range(9):
                self.cells[r][c].delete(0, tk.END)
                self.cells[r][c].config(bg=COLOR_CELL_BG, fg=COLOR_TEXT_INPUT)

if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuGUI(root)
    root.mainloop()
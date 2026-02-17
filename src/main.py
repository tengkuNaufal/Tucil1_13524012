import sys
import time
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QFileDialog,
    QGridLayout, QLabel, QVBoxLayout, QHBoxLayout, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


REGION_COLORS = {
    'A': "#FF3B3B", 'B': "#FFCC00", 'C': "#03C61D", 'D': "#006AFF", 'E': "#FF7C01", 
    'F': "#8205FF", 'G': "#FD057C", 'H': "#02D898", 'I': "#74C0FC", 'J': "#FFA94D",  
    'K': "#A9E34B", 'L': "#E599F7", 'M': "#FCC419", 'N': "#63E6BE", 'O': "#FF8787", 
    'P': "#B197FC", 'Q': "#66D9E8", 'R': "#F06595", 'S': "#D0BFFF", 'T': "#96F2D7",  
    'U': "#FFE066", 'V': "#FFA8A8", 'W': "#91A7FF", 'X': "#EEBEFA", 'Y': "#87CEEB",  
    'Z': "#F0E68C", 
}

def get_color_for_region(region):
    return REGION_COLORS[region]


class Solver(QThread):
    progress_signal = pyqtSignal(list, int)
    done_signal = pyqtSignal(list, int, int)

    def __init__(self, board):
        super().__init__()
        self.board = [list(x) for x in board]
        self.n = len(board)
        self.count = 0
        self.sol = None

    def valid(self, q):
        n = self.n

        for r1 in range(n):
            for r2 in range(r1 + 1, n):
                c1 = q[r1]
                c2 = q[r2]

                if c1 == c2:
                    return False

                if abs(r1 - r2) <= 1 and abs(c1 - c2) <= 1:
                    return False

                if self.board[r1][c1] == self.board[r2][c2]:
                    return False

        return True

    def brute_force(self, row, q):
        # jika semua baris sudah diisi
        if row == self.n:
            self.count += 1

            if self.count % 1000 == 0:
                self.progress_signal.emit(q[:], self.count)

            if self.valid(q):
                self.sol = q[:]
                return True

            return False

        # coba semua kolom untuk baris ini
        for col in range(self.n):
            q[row] = col
            if self.brute_force(row + 1, q):
                return True

        return False

    def run(self):
        start = time.time()

        q = [0] * self.n
        self.brute_force(0, q)

        elapsed = int((time.time() - start) * 1000)
        self.done_signal.emit(self.sol if self.sol else [], self.count, elapsed)


class QueensGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Queens Puzzle Solver")
        self.board = []
        self.labels = []
        self.solver = None
        self.region_list = []
        self.file_path = ""
        
        self.setStyleSheet("""
            QWidget {
                background-color: #EBEBEB;
                font-family: 'Segoe UI', Arial;
            }
            QLabel#Title {
                font-size: 18px;
                font-weight: bold;
                color: #000000;
                margin-bottom: 10px;
            }
            QLabel#Status {
                font-size: 12px;
                color: #70C8FF;
            }
            QFrame#BoardContainer {
                background-color: #FFECB8;
                border: 1px solid #333333;
                border-radius: 12px;
            }
            QPushButton {
                background-color: #FFECB8;
                color: #000000;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #D7B7FD;
            }
            QPushButton:disabled {
                background-color: #333333;
                color: #777777;
            }
            QPushButton#SaveBtn {
                background-color: #9FE481;
            }
            QPushButton#SaveBtn:hover {
                background-color: #BAE6A7;
            }
        """)

        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(25, 25, 25, 25)
        self.main_layout.setSpacing(15)

        # Header
        self.info_label = QLabel("'Load File' untuk memuat puzzle")
        self.info_label.setObjectName("Title")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(self.info_label)

        # Board
        self.board_container = QFrame()
        self.board_container.setObjectName("BoardContainer")
        self.container_layout = QVBoxLayout(self.board_container)
        
        self.grid = QGridLayout()
        self.grid.setSpacing(4) # Spasi antar cell
        self.container_layout.addLayout(self.grid)
        
        self.main_layout.addWidget(self.board_container)

        # Progress
        self.progress_label = QLabel("")
        self.progress_label.setObjectName("Status")
        self.progress_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(self.progress_label)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        self.load_button = QPushButton("LOAD FILE TXT")
        self.load_button.clicked.connect(self.load_file)
        btn_layout.addWidget(self.load_button)
        
        self.save_button = QPushButton("SIMPAN")
        self.save_button.setObjectName("SaveBtn")
        self.save_button.clicked.connect(self.save_image)
        self.save_button.setEnabled(False)
        btn_layout.addWidget(self.save_button)
        
        self.main_layout.addLayout(btn_layout)

        self.setLayout(self.main_layout)
        self.setMinimumSize(550, 650)

    

    def load_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open File", "", "Text Files (*.txt)"
        )
        if not file_path:
            return

        self.file_path = file_path

        with open(file_path, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]

        # Parse board sebagai 2D list
        self.board = [list(row) for row in lines]

        if not self.validate_input():
            QMessageBox.critical(self, "Error", "Input tidak valid! Board harus NxN.")
            return

        # Kumpulkan semua region
        self.region_list = sorted(set(ch for row in self.board for ch in row))

        self.draw_board()
        self.save_button.setEnabled(False)

        n = len(self.board)
        total = n ** n
        self.info_label.setText(
            f"Memuat Board {n}x{n}. Total kombinasi: {total:,}\n"
            f"Memulai brute force murni..."
        )

        # Start solver
        self.solver = Solver(self.board)
        self.solver.progress_signal.connect(self.live_update)
        self.solver.done_signal.connect(self.show_result)
        self.load_button.setEnabled(False)
        self.solver.start()

    def validate_input(self):
        n = len(self.board)
        if n == 0:
            return False
        for row in self.board:
            if len(row) != n:
                return False
        return True

    def draw_board(self, queens=None):
        for i in reversed(range(self.grid.count())):
            widget = self.grid.itemAt(i).widget()
            if widget: widget.setParent(None)

        self.labels = []
        n = len(self.board)
        
        cell_size = max(35, min(70, 450 // n))

        for r in range(n):
            row_labels = []
            for c in range(n):
                region = self.board[r][c]
                color = get_color_for_region(region)

                label = QLabel()
                label.setAlignment(Qt.AlignCenter)
                label.setFixedSize(cell_size, cell_size)
                
                is_queen = queens and r < len(queens) and queens[r] == c
                text = "♛" if is_queen else str(region)
                
                q_color = "#FFFFFF" if is_queen else "rgba(0,0,0,0.3)"
                font_weight = "bold" if is_queen else "normal"
                
                label.setText(text)
                label.setStyleSheet(f"""
                    background-color: {color};
                    border-radius: {cell_size // 8}px;
                    color: {q_color};
                    font-size: {cell_size // 2}px;
                    font-weight: {font_weight};
                """)

                self.grid.addWidget(label, r, c)
                row_labels.append(label)
            self.labels.append(row_labels)

    def live_update(self, queens, iterations):        
        n = len(self.board)
        if iterations % 100 != 0 and n > 8:
            return
        total = n ** n
        percent = (iterations / total) * 100
        self.progress_label.setText(
            f"Iterasi: {iterations:,} / {total:,} ({percent:.2f}%)"
        )

        for r in range(n):
            for c in range(n):
                region = self.board[r][c]
                color = get_color_for_region(region)
                
                if queens[r] == c:
                    text = "♛"
                    text_color = "#1a1a1a"
                else:
                    text = region
                    text_color = "#00000066"

                self.labels[r][c].setText(text)

    def show_result(self, solution, iterations, elapsed):
        self.load_button.setEnabled(True)
        n = len(self.board)
        total = n ** n

        if solution and len(solution) == n:
            self.draw_board(solution)
            self.info_label.setText(
                f"Solusi ditemukan!\n"
                f"Waktu: {elapsed} ms | Kasus ditinjau: {iterations:,} dari {total:,}"
            )
            self.save_button.setEnabled(True)
            self.current_solution = solution
        else:
            self.draw_board(None)
            self.info_label.setText(
                f"Tidak ada solusi ditemukan!\n"
                f"Waktu: {elapsed} ms | Semua {total:,} kombinasi sudah dicek"
            )
            self.save_button.setEnabled(False)
            self.current_solution = None
        
        self.progress_label.setText("")

    def save_image(self):
        if not hasattr(self, 'current_solution') or self.current_solution is None:
            QMessageBox.warning(self, "Peringatan", "Tidak ada solusi untuk disimpan!")
            return

        # Menentukan path output
        base_name = os.path.splitext(os.path.basename(self.file_path))[0]
        default_path = os.path.join(
            os.path.dirname(self.file_path), 
            f"{base_name}_output.png"
        )

        save_path, _ = QFileDialog.getSaveFileName(
            self, "Simpan Gambar", default_path, "PNG Files (*.png)"
        )
        
        if not save_path:
            return

        self.generate_image(save_path)
        QMessageBox.information(
            self, "Sukses", f"Gambar berhasil disimpan ke:\n{save_path}"
        )

    def generate_image(self, output_path):
        n = len(self.board)
        solution = self.current_solution

        fig, ax = plt.subplots(1, 1, figsize=(n * 0.8 + 2, n * 0.8 + 2))

        for r in range(n):
            for c in range(n):
                region = self.board[r][c]
                color = get_color_for_region(region)

                kotak = mpatches.FancyBboxPatch(
                    (c, n - 1 - r), 1, 1,
                    boxstyle="round,pad=0.02,rounding_size=0.1",
                    facecolor=color,
                    edgecolor="#333333",
                    linewidth=2
                )
                ax.add_patch(kotak)

        if solution:
            for r in range(n):
                col = solution[r]
                ax.text(
                    col + 0.5, n - 1 - r + 0.55,
                    '♛',
                    ha='center', va='center',
                    fontsize=max(20, 40 - n),
                    color='#1a1a1a',
                    fontweight='bold'
                )

        ax.set_xlim(0, n)
        ax.set_ylim(0, n)
        ax.set_aspect('equal')
        ax.axis('off')

        ax.set_title(
            f"Queens Puzzle {n}×{n} - Brute Force Murni",
            fontsize=14,
            fontweight='bold',
            pad=15
        )

        plt.tight_layout()
        plt.savefig(output_path, dpi=200, bbox_inches='tight', facecolor='white')
        plt.close(fig)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QueensGUI()
    window.show()
    sys.exit(app.exec_())

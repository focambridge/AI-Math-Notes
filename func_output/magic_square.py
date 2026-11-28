import sys
from PyQt5.QtWidgets import QApplication, QGridLayout, QLabel, QWidget
from PyQt5.QtCore import Qt, pyqtSignal, QTimer

class HoverLabel(QLabel):
    entered = pyqtSignal()
    left = pyqtSignal()

    def __init__(self, text='', row=None, col=None, parent=None):
        super().__init__(text, parent)
        self.row = row
        self.col = col
        self.timer = QTimer(self)  # Create a timer for each label
        self.timer.setSingleShot(True)  # Ensure it only fires once

    def enterEvent(self, event):
        self.entered.emit()
        self.timer.stop()  # Stop any existing timers when entering the label
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.left.emit()
        self.timer.start(200)  # Start the timer with a 200ms delay when leaving the label
        super().leaveEvent(event)

def magic_square(square, size, magic_constant, parent=None):
    print("Magic Squaring")
    
    # Create a widget that will contain the grid layout
    magic_square_widget = QWidget(parent)
    magic_square_widget.setWindowTitle("Magic Square")

    # Ensure the widget has no border or background color
    magic_square_widget.setStyleSheet("border: none; background-color: transparent;")

    layout = QGridLayout(magic_square_widget)

    row_labels = {i: [] for i in range(size)}
    col_labels = {j: [] for j in range(size)}
    original_texts = {}

    for i, row in enumerate(square):
        for j, value in enumerate(row):
            label = HoverLabel(str(value), row=i, col=j)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("font-size: 18px;")
            label.setFixedSize(75, 75)
            layout.addWidget(label, i, j)

            row_labels[i].append(label)
            col_labels[j].append(label)
            original_texts[label] = str(value)

            label.entered.connect(lambda l=label: highlight_row_col(l, row_labels, col_labels, magic_constant))

            # Set up the timer's timeout signal to reset the row and column
            label.timer.timeout.connect(lambda l=label: reset_row_col(row_labels, col_labels, original_texts, l.row, l.col))

    magic_square_widget.setLayout(layout)
    magic_square_widget.setFixedSize(size * 80, size * 80)  # Adjust size based on grid
    magic_square_widget.show()

    # Return the widget for adding it to your main window's layout if needed
    return magic_square_widget


def highlight_row_col(label, row_labels, col_labels, magic_constant):
    for l in row_labels[label.row]:
        l.setStyleSheet("background-color: red; font-size: 18px; border: 1px solid black; padding: 10px;")
        l.setText(str(magic_constant))

    for l in col_labels[label.col]:
        l.setStyleSheet("background-color: red; font-size: 18px; border: 1px solid black; padding: 10px;")
        l.setText(str(magic_constant))

def reset_row_col(row_labels, col_labels, original_texts, row, col):
    for l in row_labels[row]:
        l.setStyleSheet("font-size: 18px; border: 1px solid black; padding: 10px; background-color: none;")
        l.setText(original_texts[l])

    for l in col_labels[col]:
        l.setStyleSheet("font-size: 18px; border: 1px solid black; padding: 10px; background-color: none;")
        l.setText(original_texts[l])


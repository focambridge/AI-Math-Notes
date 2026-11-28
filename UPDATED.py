import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QLineEdit, QComboBox
from PyQt5.QtGui import QPainter, QPen, QImage, QColor, QFont, QTextDocument
from PyQt5.QtCore import Qt, QPoint, QRectF
from PIL import Image, ImageDraw
import openai
import base64
from io import BytesIO
from os import getenv

class Canvas(QWidget):
    def __init__(self, parent=None):
        super(Canvas, self).__init__(parent)
        self.image = QImage(800, 600, QImage.Format_RGB32)
        self.image.fill(Qt.white)
        self.drawing = False
        self.last_point = QPoint()
        self.text_position = QPoint(20, 20)  # Starting position for text
        self.current_text = ""  # Holds the typed text
        self.mode = "draw"  # Initial mode set to "draw"

        # Set focus policy to capture key events
        self.setFocusPolicy(Qt.StrongFocus)

    def set_mode(self, mode):
        """Sets the current mode of the canvas."""
        self.mode = mode
        print(f"Canvas mode set to: {self.mode}")

    def get_text(self):
        """Return the current text on the canvas."""
        return self.current_text

    def paintEvent(self, event):
        canvas_painter = QPainter(self)
        canvas_painter.drawImage(self.rect(), self.image, self.image.rect())
        # Draw current text on the canvas if in type mode
        if self.mode == "type":
            canvas_painter.setPen(QPen(QColor("black"), 5))
            canvas_painter.setFont(QFont("Arial", 20))
            canvas_painter.drawText(self.text_position, self.current_text)

    def mousePressEvent(self, event):
        if self.mode == "draw" and event.button() == Qt.LeftButton:
            self.drawing = True
            self.last_point = event.pos()

    def mouseMoveEvent(self, event):
        if self.mode == "draw" and (event.buttons() & Qt.LeftButton) & self.drawing:
            painter = QPainter(self.image)
            pen = QPen(Qt.black, 10, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            painter.setPen(pen)
            painter.drawLine(self.last_point, event.pos())
            self.last_point = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if self.mode == "draw" and event.button() == Qt.LeftButton:
            self.drawing = False

    def keyPressEvent(self, event):
        if self.mode == "type":
            # Add typed character to the current text
            if event.key() == Qt.Key_Backspace:
                self.current_text = self.current_text[:-1]  # Remove last character on backspace
            elif event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
                # Move to the next line on Enter key
                self.text_position.setY(self.text_position.y() + 30)
                self.current_text = ""
            else:
                self.current_text += event.text()  # Append typed character
            self.update()

    def clear(self):
        self.image.fill(Qt.white)
        self.current_text = ""
        self.text_position = QPoint(20, 20)  # Reset text position
        self.update()

class DrawingApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.canvas_width = 800
        self.canvas_height = 600
        self.initUI()
        
        self.image = Image.new("RGB", (self.canvas_width, self.canvas_height), (255, 255, 255))
        self.draw = ImageDraw.Draw(self.image)

        openai.api_key = getenv("OPENAI_KEY")
        self.client = openai

    def initUI(self):
        self.setGeometry(100, 100, self.canvas_width + 50, self.canvas_height + 200)
        self.setWindowTitle('AI Drawing Interpreter')

        main_layout = QVBoxLayout()
        input_layout = QHBoxLayout()
        
        # Drawing canvas
        self.canvas = Canvas(self)
        self.canvas.setFixedSize(self.canvas_width, self.canvas_height)
        self.canvas.setStyleSheet("border: 2px solid black; background-color: white;")

        # Input box and buttons
        self.phrase_input = QLineEdit(self)
        self.phrase_input.setPlaceholderText("Enter phrase here")
        self.phrase_input.setFont(QFont("Arial", 16))
        input_layout.addWidget(self.phrase_input)

        self.function_select = QComboBox(self)
        self.function_select.addItem("Solve Math Equation")
        self.function_select.addItem("Interpret Image")
        self.function_select.addItem("Translate to French")
        self.function_select.addItem("Suggest Next Word")
        self.function_select.currentTextChanged.connect(self.on_function_change)  # Connect to change mode
        input_layout.addWidget(self.function_select)

        calculate_button = QPushButton('Submit', self)
        calculate_button.clicked.connect(self.calculate)
        input_layout.addWidget(calculate_button)

        clear_button = QPushButton('Clear', self)
        clear_button.clicked.connect(self.clear)
        input_layout.addWidget(clear_button)

        undo_button = QPushButton('Undo', self)
        undo_button.clicked.connect(self.undo)
        input_layout.addWidget(undo_button)

        # Add the input layout and drawing canvas to the main layout
        main_layout.addWidget(self.canvas)
        main_layout.addLayout(input_layout)

        main_widget = QWidget()
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

    def on_function_change(self):
        """Change the canvas mode based on the selected function."""
        selected_function = self.function_select.currentText()
        if selected_function == "Solve Math Equation":
            self.canvas.set_mode("draw")
        else:
            self.canvas.set_mode("type")

    def clear(self):
        print("Clearing canvas")
        self.canvas.clear()

    def undo(self):
        print("Undo operation - placeholder")

    def calculate(self):
        print("Starting calculation")
        self.canvas.image.save("canvas_image.png")
        print("Saved canvas image as canvas_image.png")

        def encode_image_to_base64(image):
            buffered = BytesIO()
            image.save(buffered, format="PNG")
            base64_image = base64.b64encode(buffered.getvalue()).decode('utf-8')
            print(f"Encoded image to base64: {base64_image[:50]}...")  # Print only the first 50 characters for brevity
            return base64_image

        selected_function = self.function_select.currentText()
        # Set phrase based on mode
        if self.canvas.mode == "type":
            phrase = self.canvas.get_text()  # Get text from canvas
        else:
            phrase = self.phrase_input.text()

        print(f"Selected function: {selected_function}")
        print(f"Input phrase: {phrase}")

        base64_image = encode_image_to_base64(Image.open("canvas_image.png"))

        if selected_function == "Solve Math Equation":
            messages = [
                {
                "role": "user",
                    "content": [
                        {"type": "text", "text": "Give the answer to this math equation. Only respond with the answer. Only respond with numbers. NEVER Words. Only answer unanswered expressions. Look for equal sign with nothing on the right of it. If it has an answer already. DO NOT ANSWER it."},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{base64_image}",},
                        },
                    ],
                },

            ]
            print(f"MESSAGE: {messages}")  # Debugging statement
            response = openai.ChatCompletion.create(
                model="gpt-4o",
                messages=messages,
                max_tokens=300,
            )
        elif selected_function == "Interpret Image":
            prompt = f"Interpret what this drawing is and respond in English. Description: {phrase}"
            print(f"PROMPT: {prompt}")
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
            )
        elif selected_function == "Translate to French":
            prompt = f"Translate the following phrase to French: '{phrase}'"
            print(f"PROMPT: {prompt}")
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
            )
        elif selected_function == "Suggest Next Word":
            prompt = f"Suggest the next word for the phrase: '{phrase}'"
            print(f"PROMPT: {prompt}")
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
            )
        else:
            prompt = "Interpret what this drawing is and respond in English."
            print(f"PROMPT: {prompt}")
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
            )

        answer = response['choices'][0]['message']['content']
        self.draw_answer(answer)
        print(f"Response: {answer}")

    def draw_answer(self, answer):
        painter = QPainter(self.canvas.image)
        painter.setPen(QPen(QColor("#000000"), 5))
        painter.setFont(QFont("Arial", 50))

        # Define the rectangle where the text will be drawn
        rect = QRectF(20, 20, self.canvas.width() - 40, self.canvas.height() - 40)

        # Create a QTextDocument and set its text
        doc = QTextDocument()
        doc.setDefaultFont(QFont("Arial", 50))
        doc.setPlainText(answer)
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QComboBox
from PyQt5.QtGui import QPainter, QPen, QImage, QColor, QFont, QTextDocument
from PyQt5.QtCore import Qt, QPoint, QRectF
from PIL import Image, ImageDraw
import openai
import base64
from io import BytesIO
from os import getenv

class Canvas(QWidget):
    def __init__(self, parent=None):
        super(Canvas, self).__init__(parent)
        self.image = QImage(800, 600, QImage.Format_RGB32)
        self.image.fill(Qt.white)
        self.drawing = False
        self.last_point = QPoint()
        self.text_position = QPoint(20, 20)  # Starting position for text
        self.current_text = ""  # Holds the typed text
        self.mode = "draw"  # Initial mode set to "draw"

        # Set focus policy to capture key events
        self.setFocusPolicy(Qt.StrongFocus)

    def set_mode(self, mode):
        """Sets the current mode of the canvas."""
        self.mode = mode
        print(f"Canvas mode set to: {self.mode}")

    def get_text(self):
        """Return the current text on the canvas."""
        return self.current_text

    def paintEvent(self, event):
        canvas_painter = QPainter(self)
        canvas_painter.drawImage(self.rect(), self.image, self.image.rect())
        # Draw current text on the canvas if in type mode
        if self.mode == "type":
            canvas_painter.setPen(QPen(QColor("black"), 5))
            canvas_painter.setFont(QFont("Arial", 20))
            canvas_painter.drawText(self.text_position, self.current_text)

    def mousePressEvent(self, event):
        if self.mode == "draw" and event.button() == Qt.LeftButton:
            self.drawing = True
            self.last_point = event.pos()

    def mouseMoveEvent(self, event):
        if self.mode == "draw" and (event.buttons() & Qt.LeftButton) & self.drawing:
            painter = QPainter(self.image)
            pen = QPen(Qt.black, 10, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            painter.setPen(pen)
            painter.drawLine(self.last_point, event.pos())
            self.last_point = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if self.mode == "draw" and event.button() == Qt.LeftButton:
            self.drawing = False

    def keyPressEvent(self, event):
        if self.mode == "type":
            # Add typed character to the current text
            if event.key() == Qt.Key_Backspace:
                self.current_text = self.current_text[:-1]  # Remove last character on backspace
            elif event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
                # Move to the next line on Enter key
                self.text_position.setY(self.text_position.y() + 30)
                self.current_text = ""
            else:
                self.current_text += event.text()  # Append typed character
            self.update()

    def clear(self):
        self.image.fill(Qt.white)
        self.current_text = ""
        self.text_position = QPoint(20, 20)  # Reset text position
        self.update()

class DrawingApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.canvas_width = 800
        self.canvas_height = 600
        self.initUI()
        
        self.image = Image.new("RGB", (self.canvas_width, self.canvas_height), (255, 255, 255))
        self.draw = ImageDraw.Draw(self.image)

        openai.api_key = getenv("OPENAI_KEY")
        self.client = openai

    def initUI(self):
        self.setGeometry(100, 100, self.canvas_width + 50, self.canvas_height + 200)
        self.setWindowTitle('AI Drawing Interpreter')

        main_layout = QVBoxLayout()
        input_layout = QHBoxLayout()
        
        # Drawing canvas
        self.canvas = Canvas(self)
        self.canvas.setFixedSize(self.canvas_width, self.canvas_height)
        self.canvas.setStyleSheet("border: 2px solid black; background-color: white;")

        # Function selector and buttons
        self.function_select = QComboBox(self)
        self.function_select.addItem("Solve Math Equation")
        self.function_select.addItem("Interpret Image")
        self.function_select.addItem("Translate to French")
        self.function_select.addItem("Suggest Next Word")
        self.function_select.currentTextChanged.connect(self.on_function_change)  # Connect to change mode
        input_layout.addWidget(self.function_select)

        calculate_button = QPushButton('Submit', self)
        calculate_button.clicked.connect(self.calculate)
        input_layout.addWidget(calculate_button)

        clear_button = QPushButton('Clear', self)
        clear_button.clicked.connect(self.clear)
        input_layout.addWidget(clear_button)

        undo_button = QPushButton('Undo', self)
        undo_button.clicked.connect(self.undo)
        input_layout.addWidget(undo_button)

        # Add the input layout and drawing canvas to the main layout
        main_layout.addWidget(self.canvas)
        main_layout.addLayout(input_layout)

        main_widget = QWidget()
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

    def on_function_change(self):
        """Change the canvas mode based on the selected function."""
        selected_function = self.function_select.currentText()
        if selected_function == "Solve Math Equation":
            self.canvas.set_mode("draw")
        else:
            self.canvas.set_mode("type")

    def clear(self):
        print("Clearing canvas")
        self.canvas.clear()

    def undo(self):
        print("Undo operation - placeholder")

    def calculate(self):
        print("Starting calculation")
        self.canvas.image.save("canvas_image.png")
        print("Saved canvas image as canvas_image.png")

        def encode_image_to_base64(image):
            buffered = BytesIO()
            image.save(buffered, format="PNG")
            base64_image = base64.b64encode(buffered.getvalue()).decode('utf-8')
            print(f"Encoded image to base64: {base64_image[:50]}...")  # Print only the first 50 characters for brevity
            return base64_image

        selected_function = self.function_select.currentText()
        # Set phrase based on mode
        if self.canvas.mode == "type":
            phrase = self.canvas.get_text()  # Get text from canvas
        else:
            phrase = ""  # No phrase needed in "draw" mode

        print(f"Selected function: {selected_function}")
        print(f"Input phrase: {phrase}")

        base64_image = encode_image_to_base64(Image.open("canvas_image.png"))

        if selected_function == "Solve Math Equation":
            messages = [
                {
                "role": "user",
                    "content": [
                        {"type": "text", "text": "Give the answer to this math equation. Only respond with the answer. Only respond with numbers. NEVER Words. Only answer unanswered expressions. Look for equal sign with nothing on the right of it. If it has an answer already. DO NOT ANSWER it."},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{base64_image}",},
                        },
                    ],
                },

            ]
            print(f"MESSAGE: {messages}")  # Debugging statement
            response = openai.ChatCompletion.create(
                model="gpt-4o",
                messages=messages,
                max_tokens=300,
            )
        elif selected_function == "Interpret Image":
            prompt = f"Interpret what this drawing is and respond in English. Description: {phrase}"
            print(f"PROMPT: {prompt}")
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
            )
        elif selected_function == "Translate to French":
            prompt = f"Translate the following phrase to French: '{phrase}'"
            print(f"PROMPT: {prompt}")
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
            )
        elif selected_function == "Suggest Next Word":
            prompt = f"Suggest the next word for the phrase: '{phrase}'"
            print(f"PROMPT: {prompt}")
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
            )
        else:
            prompt = "Interpret what this drawing is and respond in English."
            print(f"PROMPT: {prompt}")
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
            )

        answer = response['choices'][0]['message']['content']
        self.draw_answer(answer)
        print(f"Response: {answer}")

    def draw_answer(self, answer):
        painter = QPainter(self.canvas.image)
        painter.setPen(QPen(QColor("#000000"), 5))
        painter.setFont(QFont("Arial", 50))

        # Define the rectangle where the text will be drawn
        rect = QRectF(20, 20, self.canvas.width() - 40, self.canvas.height() - 40)

        # Create a QTextDocument and set its text
        doc = QTextDocument()
        doc.setDefaultFont(QFont("Arial", 50))
        doc.setPlainText(answer)

       # Adjust the text width to fit within the rectangle
        doc.setTextWidth(rect.width())

        # Draw the text within the defined rectangle
        painter.save()
        painter.translate(rect.topLeft())
        doc.drawContents(painter)
        painter.restore()

        self.canvas.update()
        print("Drew answer on the canvas")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    main_window = DrawingApp()
    main_window.show()
    sys.exit(app.exec_())

       # Adjust the text width to fit within the rectangle
        doc.setTextWidth(rect.width())

        # Draw the text within the defined rectangle
        painter.save()
        painter.translate(rect.topLeft())
        doc.drawContents(painter)
        painter.restore()

        self.canvas.update()
        print("Drew answer on the canvas")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    main_window = DrawingApp()
    main_window.show()
    sys.exit(app.exec_())

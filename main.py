import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QPushButton
from PyQt5.QtGui import QPainter, QPen, QImage, QColor, QFont, QTextDocument
from PyQt5.QtCore import Qt, QPoint, QRectF
from PIL import Image, ImageDraw
import openai
import base64
from io import BytesIO
from os import getenv
import os
# Get the directory where the current script is located
script_dir = os.path.dirname(os.path.abspath(__file__))
# Set the PYTHONPATH environment variable to the script's directory
os.environ['PYTHONPATH'] = script_dir

from func_input.positive_odd_integer_greaterthan import positive_odd_integer_greaterthan
from func_output.magic_square import magic_square
from func_calculate.calculate_magic_constant import calculate_magic_constant
from func_calculate.calculate_number_series import calculate_number_series
from func_calculate.calculate_magic_square import calculate_magic_square

class Canvas(QWidget):
    def __init__(self, parent=None):
        super(Canvas, self).__init__(parent)
        self.image = QImage(1400, 800, QImage.Format_RGB32)
        self.image.fill(Qt.white)
        self.drawing = False
        self.last_point = QPoint()
        self.text_position = QPoint(20, 20)  # Starting position for text
        self.current_text = ""  # Holds the typed text
        self.mode = "draw"  # Initial mode set to "draw"
        self.parent_window = parent  # Reference to parent DrawingApp

        # Initialize additional_image as None
        self.additional_image = None

        # Load the background logo once
        self.background_logo = QImage("camb.png")  # Replace with the path to your logo
        self.background_opacity = 0.05  # Opacity for faintness

        # Set focus policy to capture key events
        self.setFocusPolicy(Qt.StrongFocus)

    def set_mode(self, mode):
        """Sets the current mode of the canvas."""
        self.mode = mode
        print(f"Canvas mode set to: {self.mode}")
        self.setFocus()  # Ensure the canvas gains focus in both modes
        self.update

    def load_additional_image(self, image_path):
        """Load an additional image to be displayed on the canvas."""
        self.additional_image = QImage(image_path)
        self.update()

    def get_text(self):
        """Return the current text on the canvas."""
        return self.current_text

    def paintEvent(self, event):
        canvas_painter = QPainter(self)
        canvas_painter.drawImage(self.rect(), self.image, self.image.rect())
        # Draw the background logo only if loaded
        if not self.background_logo.isNull():
            # Scale and position the logo
            logo_size = self.background_logo.size().scaled(self.width(), self.height(), Qt.KeepAspectRatio)
            logo_pos = QPoint((self.width() - logo_size.width()) // 2, (self.height() - logo_size.height()) // 2)
            
            # Set opacity for faintness
            canvas_painter.setOpacity(self.background_opacity)
            canvas_painter.drawImage(logo_pos, self.background_logo.scaled(logo_size))
            canvas_painter.setOpacity(1)  # Reset opacity

        # Draw additional image if available
        if self.additional_image:
            image_size = self.additional_image.size().scaled(550, 400, Qt.KeepAspectRatio)
            image_pos = QPoint((self.width() - image_size.width()) // 2, 450)
            canvas_painter.drawImage(image_pos, self.additional_image.scaled(image_size))

        rect = QRectF(20, 20, self.width() - 40, self.height() - 40)  # Define text area

        # Use QTextDocument for automatic word wrapping
        doc = QTextDocument()
        doc.setDefaultFont(QFont("Arial", 20))
        doc.setPlainText(self.current_text)
        doc.setTextWidth(rect.width())  # Set the width for text wrapping

        # Draw the QTextDocument within the defined rectangle
        canvas_painter.save()
        canvas_painter.translate(rect.topLeft())
        doc.drawContents(canvas_painter)
        canvas_painter.restore()
    
    def keyPressEvent(self, event):
        if self.mode == "type":
            if event.key() == Qt.Key_Backspace:
                # Remove last character on backspace
                self.current_text = self.current_text[:-1]
            elif event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
                # On Enter key, trigger submit action by calling calculate on parent
                if self.parent_window:
                    self.parent_window.calculate()
            else:
                # Append typed character
                self.current_text += event.text()
            self.update()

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

    def clear(self):
        self.image.fill(Qt.white)
        self.current_text = ""
        self.additional_image = None
        self.text_position = QPoint(20, 20)  # Reset text position
        self.update()

class DrawingApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.canvas_width = 1400
        self.canvas_height = 800

        subscription = getenv("SUBSCRIPTION")
        self.subscription = int(subscription) if subscription else 0  

        self.initUI()
        self.selected_function="Solve Math Equation"
        self.image = Image.new("RGB", (self.canvas_width, self.canvas_height), (255, 255, 255))
        self.draw = ImageDraw.Draw(self.image)

        openai.api_key = getenv("OPENAI_KEY")
        self.client = openai

    def initUI(self):
        self.setGeometry(100, 100, self.canvas_width + 50, self.canvas_height + 200)
        self.setWindowTitle('The Cambridge-Malevich Universal Whiteboard')

        round_button_style = """
        QPushButton {
            background-color: #D44436;       /* Button color */
            color: #F8DE4B;                    /* Text color */
            border-radius: 25px;             /* Roundness (half of button height/width) */
            min-width: 50px;
            min-height: 50px;                /* Padding to adjust button size */
            font-size: 16px;                 /* Font size */
        }   
        QPushButton:hover {
            background-color: #000000;       /* Darker shade on hover */
        }
        QPushButton:pressed {
            background-color: #916ce9;       /* Even darker shade when pressed */
        }
        """

        main_layout = QVBoxLayout()
        input_layout = QHBoxLayout()
        
        # Drawing canvas
        self.canvas = Canvas(self)
        self.canvas.setFixedSize(self.canvas_width, self.canvas_height)
        self.canvas.setStyleSheet("border: 2px solid black; background-color: white;")

        # Function selector and buttons

        if self.subscription > 99:
            suggest_button = QPushButton('Suggest Next Word', self)
            suggest_button.setStyleSheet(round_button_style)
            suggest_button.clicked.connect(lambda: self.on_function_change("Suggest Next Word"))
            input_layout.addWidget(suggest_button)

            suggest_button = QPushButton('Solve Math Equation', self)
            suggest_button.setStyleSheet(round_button_style)
            suggest_button.clicked.connect(lambda: self.on_function_change("Solve Math Equation"))
            input_layout.addWidget(suggest_button)

        if self.subscription > 199:
            suggest_button = QPushButton('Translate to French', self)
            suggest_button.setStyleSheet(round_button_style)
            suggest_button.clicked.connect(lambda: self.on_function_change("Translate to French"))
            input_layout.addWidget(suggest_button)

            suggest_button = QPushButton('Interpret Image', self)
            suggest_button.setStyleSheet(round_button_style)
            suggest_button.clicked.connect(lambda: self.on_function_change("Interpret Image"))
            input_layout.addWidget(suggest_button)

        if self.subscription > 299:
            suggest_button = QPushButton('Magic Square', self)
            suggest_button.setStyleSheet(round_button_style)
            suggest_button.clicked.connect(lambda: self.on_function_change("Magic Square"))
            input_layout.addWidget(suggest_button)

            suggest_button = QPushButton('Assess English', self)
            suggest_button.setStyleSheet(round_button_style)
            suggest_button.clicked.connect(lambda: self.on_function_change("Assess English"))
            input_layout.addWidget(suggest_button)

            
        calculate_button = QPushButton('Submit', self)
        calculate_button.clicked.connect(self.calculate)
        input_layout.addWidget(calculate_button)

        clear_button = QPushButton('Clear', self)
        clear_button.clicked.connect(self.clear)
        input_layout.addWidget(clear_button)

        # Add the input layout and drawing canvas to the main layout
        main_layout.addWidget(self.canvas)
        main_layout.addLayout(input_layout)

        main_widget = QWidget()
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

    def on_function_change(self, selected_function):
        """Change the canvas mode based on the selected function."""
        self.canvas.clear()
        self.selected_function = selected_function
        if selected_function == "Solve Math Equation" or selected_function == "Interpret Image" or selected_function == "Magic Square":
            if selected_function == "Magic Square":
                self.canvas.current_text = "A magic square is filled with a non-repeating sequence of numbers such that every row column and diagonal totals the same amount. Please draw an odd number to represent how big the square should be - e.g. 3 = a square with 3 numbers per side. \n\n"
            self.canvas.set_mode("draw")
        elif selected_function == "Assess English":
            self.canvas.set_mode("type")
            self.canvas.load_additional_image("andrews.png")  # Load the image
            self.canvas.current_text = "Please write, as eloquently as you can, about what you see in this picture: \n\n"
        else:
            self.canvas.set_mode("type")
 
        # Set focus on the canvas in both draw and type modes
        self.canvas.setFocus()

    def clear(self):
        print("Clearing canvas")
        for child in self.canvas.findChildren(QWidget):
            child.deleteLater()  # Remove each child widget
        self.canvas.clear()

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

        selected_function = self.selected_function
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
            response = openai.ChatCompletion.create(
                model="gpt-4o",
                messages=messages,
                max_tokens=300,
            )
        elif selected_function == "Interpret Image":
            messages = [
                {
                "role": "user",
                    "content": [
                        {"type": "text", "text": "Here is a simple line drawing done by a child. Imagine it is a basic ascii object or a simple logo or an emojii. Tell me your best interpretation of what the image might represent."},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{base64_image}",},
                        },
                    ],
                },

            ]
            response = openai.ChatCompletion.create(
                model="gpt-4o",
                messages=messages,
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
        elif selected_function == "Assess English":
            prompt = f"The finest English language response here is 'This is a portrait of a married couple. The husband is standing with a hunting rifle slung under one arm . The wife is seated in a silk attire of sheer blue. A working hound sniffs at the gun. The couple are portrayed in front of a solid old oak tree. They are situated in a landscape of rolling fields, under a threatening sky.'. The most basic answer is: 'A man and a woman. The man is holding a gun. The woman is wearing a blue dress. There is a dog. There is a tree. They are in a field. There are clouds.' The picture is 'Mr and Mrs Andrews' by Thomas Gainsborough. Given the user response {phrase} to a question about what is in the picture, please assess the English capability of the non-native responder, in gentle terms, but comprehensive. If possible also suggest a CEFR level for the response."
            print(f"PROMPT: {prompt}")
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
            )
        elif selected_function == "Magic Square":
            messages = [
                {
                "role": "user",
                    "content": [
                        {"type": "text", "text": "What is this number? Just respond with the number. No text. No punctuation"},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{base64_image}",},
                        },
                    ],
                },

            ]
            response = openai.ChatCompletion.create(
                model="gpt-4o",
                messages=messages,
                max_tokens=300,
            )
        else:
            prompt = "Respond with a random message indicating an error in code"
            print(f"PROMPT: {prompt}")
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
            )

        answer = response['choices'][0]['message']['content']
        if (selected_function != "Magic Square"):
            self.draw_answer(answer, selected_function)
            print(f"Response: {answer}")
        else:
            # Convert the content to an integer only if needed, without reassigning `response`
            response_number = int(answer)
            print (f"MAGIC RESPONSE NUMBER: {response_number}")
            number_series = calculate_number_series(response_number*response_number)
            magic_constant = calculate_magic_constant(response_number)
            square = calculate_magic_square(number_series)
            self.canvas.clear()
            magic_square_widget = magic_square(square, response_number, magic_constant, parent=self.canvas)
            layout = self.canvas.layout() or QVBoxLayout()  # Use existing layout or create a new one
            layout.addStretch(1)  # Add stretch to center the widget vertically
            layout.addWidget(magic_square_widget, alignment=Qt.AlignCenter)  # Center horizontally
            layout.addStretch(1)  # Add stretch to balance below the widget
            self.canvas.setLayout(layout) 

    def draw_answer(self, answer, selected_function):
        painter = QPainter(self.canvas.image)
        painter.setPen(QPen(QColor("#000000"), 5))
        painter.setFont(QFont("Arial", 50))

        # Define the rectangle where the text will be drawn
        if selected_function == "Interpret Image":
            rect = QRectF(20, 20, self.canvas.width() - 40, self.canvas.height() - 100)
        else:
            rect = QRectF(120, 220, self.canvas.width() - 120, self.canvas.height() - 220)

        # Create a QTextDocument and set its text
        doc = QTextDocument()
        if selected_function == "Assess English" or selected_function == "Interpret Image":
            doc.setDefaultFont(QFont("Arial", 14))
        else:
            doc.setDefaultFont(QFont("Arial", 100))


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

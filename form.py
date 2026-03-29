import sys
import pypyodbc
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QLabel, QLineEdit, QRadioButton,
    QComboBox, QPushButton, QMessageBox, QWidget,
    QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox
)
from PyQt5.QtGui import QFont


class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("University Students CRUD System")
        self.showMaximized()

        self.current_index = 0
        self.records = []

        self.setup_ui()
        self.connect_db()
        self.load_records()

    def setup_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        main_layout = QHBoxLayout()

        font_label = QFont("Arial", 14)
        font_input = QFont("Arial", 13)
        font_btn = QFont("Arial", 12)

        # ================= LEFT SIDE (FORM) =================
        form_group = QGroupBox("Student Details")
        form_layout = QGridLayout()

        self.labels_inputs = {}

        fields = [
            "Reg Number", "Second Name", "Surname",
            "Course", "County", "Gender",
            "Department", "School"
        ]

        for i, name in enumerate(fields):
            lbl = QLabel(name)
            lbl.setFont(font_label)

            if name == "County":
                inp = QComboBox()
                inp.addItems(["Kwale", "Mombasa", "Nairobi", "Kisii", "Kakamega"])
                inp.setFont(font_input)

            elif name == "Gender":
                gender_layout = QHBoxLayout()
                self.radioMale = QRadioButton("Male")
                self.radioFemale = QRadioButton("Female")
                self.radioOther = QRadioButton("Others")

                self.radioMale.setFont(font_input)
                self.radioFemale.setFont(font_input)
                self.radioOther.setFont(font_input)

                self.radioMale.setChecked(True)

                gender_layout.addWidget(self.radioMale)
                gender_layout.addWidget(self.radioFemale)
                gender_layout.addWidget(self.radioOther)

                form_layout.addWidget(lbl, i, 0)
                form_layout.addLayout(gender_layout, i, 1)

                self.labels_inputs[name] = None
                continue

            else:
                inp = QLineEdit()
                inp.setFont(font_input)

            form_layout.addWidget(lbl, i, 0)
            form_layout.addWidget(inp, i, 1)
            self.labels_inputs[name] = inp

        form_group.setLayout(form_layout)

        # ================= RIGHT SIDE =================
        right_layout = QVBoxLayout()

        # Search
        search_group = QGroupBox("Search")
        search_layout = QHBoxLayout()

        self.leSearch = QLineEdit()
        self.leSearch.setFont(font_input)

        btn_search = QPushButton("Search")
        btn_search.setFont(font_btn)
        btn_search.clicked.connect(self.search_student)

        search_layout.addWidget(QLabel("Reg Number:"))
        search_layout.addWidget(self.leSearch)
        search_layout.addWidget(btn_search)

        search_group.setLayout(search_layout)

        # Buttons
        btn_group = QGroupBox("Actions")
        btn_layout = QGridLayout()

        buttons = [
            ("Add", self.add_student),
            ("Update", self.update_student),
            ("Delete", self.delete_student),
            ("Reset", self.reset_form),
            ("Previous", self.previous_record),
            ("Next", self.next_record),
        ]

        for i, (text, func) in enumerate(buttons):
            btn = QPushButton(text)
            btn.setFont(font_btn)
            btn.setMinimumHeight(50)
            btn.clicked.connect(func)
            btn_layout.addWidget(btn, i // 2, i % 2)

        btn_group.setLayout(btn_layout)

        right_layout.addWidget(search_group)
        right_layout.addWidget(btn_group)

        # ================= ADD TO MAIN =================
        main_layout.addWidget(form_group, 2)
        main_layout.addLayout(right_layout, 1)

        main_widget.setLayout(main_layout)

    # ================= DATABASE =================
    def connect_db(self):
        self.conn = pypyodbc.connect("""
            Driver={SQL Server};
            Server=Maina\\SQLEXPRESS;
            Database=University;
            Trusted_Connection=yes;
        """)
        self.cursor = self.conn.cursor()

    def load_records(self):
        self.cursor.execute("SELECT * FROM Students")
        self.records = self.cursor.fetchall()

    # ================= DATA =================
    def get_data(self):
        reg = self.labels_inputs["Reg Number"].text()
        second = self.labels_inputs["Second Name"].text()
        surname = self.labels_inputs["Surname"].text()
        course = self.labels_inputs["Course"].text()
        county = self.labels_inputs["County"].currentText()
        dept = self.labels_inputs["Department"].text()
        school = self.labels_inputs["School"].text()

        gender = "Male" if self.radioMale.isChecked() else \
                 "Female" if self.radioFemale.isChecked() else "Others"

        return reg, second, surname, course, county, gender, dept, school

    def fill_form(self, data):
        if not data:
            return

        self.labels_inputs["Reg Number"].setText(data[0])
        self.labels_inputs["Second Name"].setText(data[1])
        self.labels_inputs["Surname"].setText(data[2])
        self.labels_inputs["Course"].setText(data[3])
        self.labels_inputs["County"].setCurrentText(data[4])

        self.radioMale.setChecked(data[5] == "Male")
        self.radioFemale.setChecked(data[5] == "Female")
        self.radioOther.setChecked(data[5] == "Others")

        self.labels_inputs["Department"].setText(data[6])
        self.labels_inputs["School"].setText(data[7])

    def reset_form(self):
        for widget in self.labels_inputs.values():
            if isinstance(widget, QLineEdit):
                widget.clear()
            elif isinstance(widget, QComboBox):
                widget.setCurrentIndex(0)

        self.radioMale.setChecked(True)
        self.leSearch.clear()

    # ================= CRUD =================
    def add_student(self):
        try:
            self.cursor.execute("""
                INSERT INTO Students VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, self.get_data())
            self.conn.commit()
            QMessageBox.information(self, "Success", "Student Added")
            self.load_records()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def update_student(self):
        data = self.get_data()
        try:
            self.cursor.execute("""
                UPDATE Students SET
                SecondName=?, Surname=?, Course=?, County=?,
                Gender=?, Department=?, School=?
                WHERE RegNo=?
            """, (data[1], data[2], data[3], data[4],
                  data[5], data[6], data[7], data[0]))
            self.conn.commit()
            QMessageBox.information(self, "Success", "Updated")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def delete_student(self):
        reg = self.labels_inputs["Reg Number"].text()
        try:
            self.cursor.execute("DELETE FROM Students WHERE RegNo=?", (reg,))
            self.conn.commit()
            QMessageBox.information(self, "Success", "Deleted")
            self.reset_form()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # ================= NAVIGATION =================
    def previous_record(self):
        if self.records:
            self.current_index = max(0, self.current_index - 1)
            self.fill_form(self.records[self.current_index])

    def next_record(self):
        if self.records:
            self.current_index = min(len(self.records) - 1, self.current_index + 1)
            self.fill_form(self.records[self.current_index])

    # ================= SEARCH =================
    def search_student(self):
        reg = self.leSearch.text()
        self.cursor.execute("SELECT * FROM Students WHERE RegNo=?", (reg,))
        result = self.cursor.fetchone()

        if result:
            self.fill_form(result)
        else:
            QMessageBox.information(self, "Not Found", "Student not found")

    def closeEvent(self, event):
        self.conn.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    window.show()
    sys.exit(app.exec_())
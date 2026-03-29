import sys
import pypyodbc
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QLabel, QLineEdit, QRadioButton,
    QComboBox, QPushButton, QMessageBox, QWidget
)

class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("University Students CRUD")
        self.setGeometry(100, 100, 700, 400)
        self.current_index = 0
        self.records = []

        self.setup_ui()
        self.connect_db()
        self.load_records()

    def setup_ui(self):
        # Labels
        labels = ["Reg Number", "Second Name", "Surname", "Course", "County",
                  "Gender", "Department", "School", "Search"]
        positions = [(20, 20), (20, 60), (20, 100), (20, 140), (20, 180),
                     (20, 220), (20, 280), (20, 320), (400, 60)]
        self.label_widgets = []
        for text, pos in zip(labels, positions):
            lbl = QLabel(text, self)
            lbl.move(*pos)
            self.label_widgets.append(lbl)

        # LineEdits
        self.leReg = QLineEdit(self)
        self.leReg.setGeometry(120, 20, 200, 25)

        self.leSecond = QLineEdit(self)
        self.leSecond.setGeometry(120, 60, 200, 25)

        self.leSurname = QLineEdit(self)
        self.leSurname.setGeometry(120, 100, 200, 25)

        self.leCourse = QLineEdit(self)
        self.leCourse.setGeometry(120, 140, 200, 25)

        self.comboCounty = QComboBox(self)
        self.comboCounty.setGeometry(120, 180, 200, 25)
        counties = ["Kwale", "Mombasa", "Nairobi", "Kisii", "Kakamega"]
        self.comboCounty.addItems(counties)

        # Gender radio buttons
        self.radioMale = QRadioButton("Male", self)
        self.radioMale.move(120, 220)
        self.radioFemale = QRadioButton("Female", self)
        self.radioFemale.move(180, 220)
        self.radioOther = QRadioButton("Others", self)
        self.radioOther.move(260, 220)

        self.leDept = QLineEdit(self)
        self.leDept.setGeometry(120, 280, 200, 25)

        self.leSchool = QLineEdit(self)
        self.leSchool.setGeometry(120, 320, 200, 25)

        self.leSearch = QLineEdit(self)
        self.leSearch.setGeometry(460, 60, 200, 25)

        # Buttons
        self.btnAdd = QPushButton("Add New", self)
        self.btnAdd.setGeometry(350, 20, 100, 25)
        self.btnUpdate = QPushButton("Update", self)
        self.btnUpdate.setGeometry(460, 20, 100, 25)
        self.btnDelete = QPushButton("Delete", self)
        self.btnDelete.setGeometry(570, 20, 100, 25)
        self.btnReset = QPushButton("Reset", self)
        self.btnReset.setGeometry(350, 60, 100, 25)
        self.btnPrev = QPushButton("Previous", self)
        self.btnPrev.setGeometry(350, 100, 100, 25)
        self.btnNext = QPushButton("Next", self)
        self.btnNext.setGeometry(460, 100, 100, 25)
        self.btnSearch = QPushButton("Search", self)
        self.btnSearch.setGeometry(670, 60, 60, 25)

        # Connect buttons to functions
        self.btnAdd.clicked.connect(self.add_student)
        self.btnUpdate.clicked.connect(self.update_student)
        self.btnDelete.clicked.connect(self.delete_student)
        self.btnReset.clicked.connect(self.reset_form)
        self.btnPrev.clicked.connect(self.previous_record)
        self.btnNext.clicked.connect(self.next_record)
        self.btnSearch.clicked.connect(self.search_student)

    # Database connection
    def connect_db(self):
        self.conn = pypyodbc.connect("""
            Driver={SQL Server};
            Server=Maina\\SQLEXPRESS;
            Database=University;
            Trusted_Connection=yes;
        """)
        self.cursor = self.conn.cursor()

    # Load all records
    def load_records(self):
        self.cursor.execute("SELECT * FROM Students")
        self.records = self.cursor.fetchall()

    # Get data from form
    def get_data(self):
        reg = self.leReg.text()
        second = self.leSecond.text()
        surname = self.leSurname.text()
        course = self.leCourse.text()
        county = self.comboCounty.currentText()
        dept = self.leDept.text()
        school = self.leSchool.text()

        if self.radioMale.isChecked():
            gender = "Male"
        elif self.radioFemale.isChecked():
            gender = "Female"
        else:
            gender = "Others"

        return reg, second, surname, course, county, gender, dept, school

    # Fill form
    def fill_form(self, data):
        if not data:
            return
        self.leReg.setText(data[0])
        self.leSecond.setText(data[1])
        self.leSurname.setText(data[2])
        self.leCourse.setText(data[3])
        self.comboCounty.setCurrentText(data[4])
        gender = data[5]
        self.radioMale.setChecked(gender=="Male")
        self.radioFemale.setChecked(gender=="Female")
        self.radioOther.setChecked(gender=="Others")
        self.leDept.setText(data[6])
        self.leSchool.setText(data[7])

    # Reset form
    def reset_form(self):
        self.leReg.clear()
        self.leSecond.clear()
        self.leSurname.clear()
        self.leCourse.clear()
        self.comboCounty.setCurrentIndex(0)
        self.radioMale.setChecked(False)
        self.radioFemale.setChecked(False)
        self.radioOther.setChecked(False)
        self.leDept.clear()
        self.leSchool.clear()
        self.leSearch.clear()

    # Add student
    def add_student(self):
        data = self.get_data()
        try:
            self.cursor.execute("""
                INSERT INTO Students (RegNo, SecondName, Surname, Course, County, Gender, Department, School)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, data)
            self.conn.commit()
            QMessageBox.information(self, "Success", "Student added!")
            self.load_records()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # Update student
    def update_student(self):
        data = self.get_data()
        try:
            self.cursor.execute("""
                UPDATE Students
                SET SecondName=?, Surname=?, Course=?, County=?, Gender=?, Department=?, School=?
                WHERE RegNo=?
            """, (data[1], data[2], data[3], data[4], data[5], data[6], data[7], data[0]))
            self.conn.commit()
            QMessageBox.information(self, "Success", "Student updated!")
            self.load_records()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # Delete student
    def delete_student(self):
        reg = self.leReg.text()
        try:
            self.cursor.execute("DELETE FROM Students WHERE RegNo=?", (reg,))
            self.conn.commit()
            QMessageBox.information(self, "Success", "Student deleted!")
            self.reset_form()
            self.load_records()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # Previous record
    def previous_record(self):
        if self.records:
            self.current_index = max(0, self.current_index-1)
            self.fill_form(self.records[self.current_index])

    # Next record
    def next_record(self):
        if self.records:
            self.current_index = min(len(self.records)-1, self.current_index+1)
            self.fill_form(self.records[self.current_index])

    # Search by RegNo
    def search_student(self):
        reg = self.leSearch.text()
        self.cursor.execute("SELECT * FROM Students WHERE RegNo=?", (reg,))
        result = self.cursor.fetchone()
        if result:
            self.fill_form(result)
        else:
            QMessageBox.information(self, "Not Found", "No student found with this Reg Number.")

    # Close event
    def closeEvent(self, event):
        self.conn.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    window.show()
    sys.exit(app.exec_())
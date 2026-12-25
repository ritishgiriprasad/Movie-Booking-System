
from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QLineEdit,
    QMessageBox,
)
from PyQt6.QtCore import Qt

from admin import get_all_admins, create_admin, delete_admin


class AdminManager(QWidget):

    def __init__(self, admin):
        super().__init__()

        self.admin = admin

        self.setWindowTitle("Manage Administrators")
        self.resize(850, 550)

        self.setup_ui()
        self.load_admins()

    def setup_ui(self):

        layout = QVBoxLayout()

        title = QLabel("Manage Administrators")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.admin_table = QTableWidget()
        self.admin_table.setColumnCount(4)
        self.admin_table.setHorizontalHeaderLabels([
            "Admin ID",
            "Username",
            "Email",
            "Role"
        ])

        self.admin_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.admin_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(title)
        layout.addWidget(self.admin_table)

        # New administrator form
        form_title = QLabel("Create New Administrator")

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        layout.addWidget(form_title)
        layout.addWidget(self.username_input)
        layout.addWidget(self.email_input)
        layout.addWidget(self.password_input)

        # Buttons
        button_layout = QHBoxLayout()

        create_btn = QPushButton("Create Administrator")
        create_btn.clicked.connect(self.add_admin)

        delete_btn = QPushButton("Delete Selected Administrator")
        delete_btn.clicked.connect(self.remove_admin)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.load_admins)

        button_layout.addWidget(create_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addWidget(refresh_btn)

        layout.addLayout(button_layout)

        self.setLayout(layout)

    def load_admins(self):

        try:
            admins = get_all_admins(self.admin["id"])

            self.admin_table.setRowCount(len(admins))

            for row, admin in enumerate(admins):

                self.admin_table.setItem(
                    row, 0,
                    QTableWidgetItem(str(admin["admin_id"]))
                )

                self.admin_table.setItem(
                    row, 1,
                    QTableWidgetItem(admin["username"])
                )

                self.admin_table.setItem(
                    row, 2,
                    QTableWidgetItem(admin["email"])
                )

                self.admin_table.setItem(
                    row, 3,
                    QTableWidgetItem(admin["role"])
                )

            self.admin_table.resizeColumnsToContents()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )

    def add_admin(self):

        username = self.username_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text()

        if not username or not email or not password:

            QMessageBox.warning(
                self,
                "Missing Information",
                "Please fill in all fields."
            )
            return

        try:
            create_admin(
                self.admin["id"],
                username,
                email,
                password
            )

            QMessageBox.information(
                self,
                "Success",
                "Administrator account created successfully."
            )

            self.username_input.clear()
            self.email_input.clear()
            self.password_input.clear()

            self.load_admins()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )

    def remove_admin(self):

        selected_row = self.admin_table.currentRow()

        if selected_row < 0:

            QMessageBox.warning(
                self,
                "No Selection",
                "Please select an administrator to delete."
            )
            return

        admin_id = int(
            self.admin_table.item(selected_row, 0).text()
        )

        username = self.admin_table.item(
            selected_row, 1
        ).text()

        confirmation = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete {username}?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            delete_admin(self.admin["id"], admin_id)

            QMessageBox.information(
                self,
                "Success",
                "Administrator account deleted successfully."
            )

            self.load_admins()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )

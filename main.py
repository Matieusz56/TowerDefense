import sys
from PyQt5.QtWidgets import QApplication, QDialog
from game_window import GameWindow
from size_selection_dialog import SizeSelectionDialog

if __name__ == "__main__":
    app = QApplication(sys.argv)

    size_dialog = SizeSelectionDialog()
    if size_dialog.exec_() == QDialog.Accepted:
        grid_size = size_dialog.get_selected_size()
        mode_data = size_dialog.get_selected_mode()
        network_settings = size_dialog.get_network_settings()

        window = GameWindow(
            grid_size=grid_size,
            game_type=mode_data["game_type"],
            game_mode=mode_data["play_mode"],
            network_settings=network_settings if mode_data["play_mode"] == "network" else None
        )
        window.main_widget.show()
        sys.exit(app.exec_())
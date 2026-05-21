"""Application entry point for Student Performance Analyzer."""

from controllers.app_controller import AppController


if __name__ == "__main__":
    app = AppController()
    app.mainloop()

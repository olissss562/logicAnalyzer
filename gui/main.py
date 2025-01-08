# This Python file uses the following encoding: utf-8
import sys
from pathlib import Path

from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6 import QtCore
from PySide6.QtCore import QObject, Slot

class MyFunctions(QObject):
    def __init__(self):
            super().__init__()

    @Slot(str)
    def urlToString(self, url):
        x = url.split("/")
        return x[len(x) - 1]

def qt_message_handler(mode, context, message):
    print("[%s]: %s (%s:%d, %s)" % (mode, message, context.file, context.line, context.file))


if __name__ == "__main__":
    QtCore.qInstallMessageHandler(qt_message_handler)
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()

    my_functions = MyFunctions()
    engine.rootContext().setContextProperty("my_functions", my_functions)

    qml_file = Path(__file__).resolve().parent / "main.qml"
    engine.load(qml_file)

    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec())

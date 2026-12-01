"""Optional startup check for the packaged VISION executable."""
import os

if os.environ.get('VISION_STARTUP_CHECK') == '1':
    import json
    from pathlib import Path
    import sys
    import traceback
    from PyQt5 import QtCore, QtWidgets

    result_path = Path(os.environ['VISION_STARTUP_RESULT'])
    result_path.parent.mkdir(parents=True, exist_ok=True)
    real_exec = QtWidgets.QApplication.exec_

    def fail(exception_type, exception, tb):
        result_path.write_text(json.dumps({
            'result': 'FAIL', 'error': str(exception),
            'traceback': ''.join(traceback.format_exception(exception_type, exception, tb))
        }), encoding='utf-8')
        os._exit(1)

    sys.excepthook = fail

    def critical(*args, **kwargs):
        raise RuntimeError('Application error dialog: ' + repr(args[1:]))

    QtWidgets.QMessageBox.critical = critical

    def checked_exec(self):
        # The historical entry point replaces sys.excepthook during import.
        sys.excepthook = fail

        def inspect():
            windows = [{'class': w.__class__.__name__, 'title': w.windowTitle(),
                        'visible': w.isVisible(),
                        'widgets': len(w.findChildren(QtWidgets.QWidget))}
                       for w in self.topLevelWidgets()
                       if w.__class__.__name__ == 'MainWindow']
            passed = any(w['title'] == 'VISION' and w['visible'] and
                         w['widgets'] >= 1200 for w in windows)
            result_path.write_text(json.dumps({
                'result': 'PASS' if passed else 'FAIL', 'windows': windows,
                'frozen': bool(getattr(sys, 'frozen', False)), 'python': sys.version
            }, indent=2), encoding='utf-8')
            self.exit(0 if passed else 2)

        QtCore.QTimer.singleShot(1000, inspect)
        return real_exec()

    QtWidgets.QApplication.exec_ = checked_exec

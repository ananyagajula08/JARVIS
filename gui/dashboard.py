
import sys
import math

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QLabel,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget
)

from PySide6.QtCore import Qt, QTimer, QRectF, Signal 
from PySide6.QtGui import (
    QFont,
    QPainter,
    QPen,
    QColor,
    QRadialGradient,
    QBrush
)


class ArcReactor(QWidget):

    def __init__(self):
        super().__init__()

        self.setMinimumSize(320, 320)

        self.angle = 0
        self.pulse = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(30)

    def animate(self):
        self.angle = (self.angle + 1) % 360
        self.pulse += 0.08
        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center_x = self.width() / 2
        center_y = self.height() / 2

        painter.translate(center_x, center_y)

        blue = QColor("#00d9ff")

        # Outer glow
        glow = QRadialGradient(0, 0, 145)
        glow.setColorAt(0, QColor(0, 180, 255, 35))
        glow.setColorAt(1, QColor(0, 20, 50, 0))

        painter.setBrush(QBrush(glow))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(-145, -145, 290, 290))

        # Outer circular rings
        for radius, width, alpha in [
            (125, 2, 100),
            (112, 2, 180),
            (95, 2, 140),
            (72, 2, 200)
        ]:
            pen = QPen(QColor(0, 217, 255, alpha))
            pen.setWidth(width)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(
                QRectF(-radius, -radius, radius * 2, radius * 2)
            )

        # Rotating ring
        painter.save()
        painter.rotate(self.angle)

        pen = QPen(blue, 4)
        painter.setPen(pen)

        painter.drawArc(
            QRectF(-112, -112, 224, 224),
            0, 110 * 16
        )

        painter.drawArc(
            QRectF(-112, -112, 224, 224),
            180 * 16, 90 * 16
        )

        painter.restore()

        # Rotating outer markings
        painter.save()
        painter.rotate(-self.angle * 0.6)

        pen = QPen(QColor("#00aaff"), 2)
        painter.setPen(pen)

        for i in range(36):
            painter.save()
            painter.rotate(i * 10)
            painter.drawLine(0, -128, 0, -136)
            painter.restore()

        painter.restore()

        # Inner core pulse
        core_size = 32 + math.sin(self.pulse) * 5

        core = QRadialGradient(0, 0, core_size * 2)
        core.setColorAt(0, QColor("#ffffff"))
        core.setColorAt(0.25, QColor("#00eaff"))
        core.setColorAt(0.65, QColor(0, 130, 255, 180))
        core.setColorAt(1, QColor(0, 80, 200, 0))

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(core))

        painter.drawEllipse(
            QRectF(
                -core_size * 2,
                -core_size * 2,
                core_size * 4,
                core_size * 4
            )
        )

        painter.end()


class VoiceVisualizer(QWidget):

    def __init__(self):
        super().__init__()

        self.setMinimumHeight(90)
        self.bars = [15] * 45
        self.phase = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(45)

    def animate(self):
        self.phase += 0.25

        for i in range(len(self.bars)):
            wave = math.sin(self.phase + i * 0.35)
            wave2 = math.sin(self.phase * 1.5 + i * 0.18)

            self.bars[i] = 12 + abs(wave * wave2) * 45

        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        bar_width = 5
        gap = 5

        total_width = len(self.bars) * (bar_width + gap)
        start_x = (self.width() - total_width) / 2

        center_y = self.height() / 2

        for i, height in enumerate(self.bars):

            x = start_x + i * (bar_width + gap)

            color = QColor("#00d9ff")
            color.setAlpha(min(255, 100 + int(height * 3)))

            pen = QPen(color)
            pen.setWidth(bar_width)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)

            painter.setPen(pen)

            painter.drawLine(
                int(x),
                int(center_y - height / 2),
                int(x),
                int(center_y + height / 2)
            )

        painter.end()


class ActivityPanel(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("SYSTEM ACTIVITY")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #00d9ff;")

        self.activity_list = QListWidget()

        self.activity_list.setStyleSheet("""
            QListWidget {
                background-color: #081525;
                color: #00d9ff;
                border: 1px solid #12405a;
                padding: 8px;
                font-size: 12px;
            }

            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #123044;
            }
        """)

        self.add_activity("JARVIS system initialized")
        self.add_activity("Arc Reactor online")
        self.add_activity("Voice visualizer active")
        self.add_activity("Waiting for commands...")

        layout.addWidget(title)
        layout.addWidget(self.activity_list)

        self.setLayout(layout)

    def add_activity(self, message):
        self.activity_list.addItem("» " + message)
        self.activity_list.scrollToBottom()

        # Keep only the latest 50 activities
        while self.activity_list.count() > 50:
            self.activity_list.takeItem(0)


class JarvisDashboard(QMainWindow):
    activity_signal = Signal(str)

    def __init__(self):
        super().__init__()

        self.setWindowTitle("J.A.R.V.I.S")
        self.setGeometry(100, 100, 1200, 750)

        central_widget = QWidget()

        central_widget.setStyleSheet("""
            QWidget {
                background-color: #050b16;
                color: #00d9ff;
            }
        """)

        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(30)

        # Title
        title = QLabel("J.A.R.V.I.S")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        title.setStyleSheet("color: #00d9ff;")

        # Subtitle
        subtitle = QLabel(
            "JUST A RATHER VERY INTELLIGENT SYSTEM"
        )
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont("Arial", 11))
        subtitle.setStyleSheet("color: #668da8;")

        # Existing animations
        reactor = ArcReactor()
        visualizer = VoiceVisualizer()

        # System status
        status = QLabel("● SYSTEM ONLINE")
        status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status.setFont(QFont("Arial", 13))
        status.setStyleSheet("color: #00ffae;")

        # Center panel
        center_panel = QWidget()

        center_layout = QVBoxLayout()
        center_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        center_layout.addWidget(
            reactor,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        center_layout.addWidget(visualizer)
        center_layout.addSpacing(15)
        center_layout.addWidget(status)

        center_panel.setLayout(center_layout)

        # Activity panel
        activity_panel = ActivityPanel()
        self.activity_panel = ActivityPanel()
        self.activity_signal.connect(self.log_activity)
        self.log_activity("Activity logging is working")

        content_layout.addWidget(center_panel, 3)
        content_layout.addWidget(self.activity_panel, 2)

        # Assemble dashboard
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)
        main_layout.addSpacing(20)
        main_layout.addLayout(content_layout)

        central_widget.setLayout(main_layout)

    def log_activity(self, message):
        self.activity_panel.add_activity(message)


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = JarvisDashboard()
    window.show()

    sys.exit(app.exec())

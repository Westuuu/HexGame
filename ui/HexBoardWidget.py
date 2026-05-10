import math

from PyQt6.QtCore import Qt, pyqtSignal, QPointF
from PyQt6.QtGui import QPolygonF, QBrush, QColor, QPen
from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsPolygonItem


class HexBoardWidget(QGraphicsView):
    hexClicked = pyqtSignal(int, int)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        self.size = 11
        self.radius = 18.0
        self.itemsByCoord = {}
        self.state = None

        self._buildBoard()

    def setState(self, state):
        self.state = state
        self.size = state.boardSize
        self._buildBoard()
        self._renderState()

    def _buildBoard(self):
        self.scene.clear()
        self.itemsByCoord = {}

        for x in range(self.size):
            for y in range(self.size):
                center = self._centerFor(x, y)
                poly = self._hexPolygon(center, self.radius)

                item = QGraphicsPolygonItem(poly)
                item.setPen(self._edge_pen(x, y))
                item.setBrush(QBrush(QColor(Qt.GlobalColor.lightGray)))
                item.setData(0, x)
                item.setData(1, y)

                self.scene.addItem(item)
                self.itemsByCoord[(x, y)] = item

        self.setSceneRect(self.scene.itemsBoundingRect())

    def _renderState(self):
        if not self.state:
            return

        board = self.state.getBoardState()

        for (x, y), item in self.itemsByCoord.items():
            owner = board.get((x, y))
            if owner == 1:
                item.setBrush(QBrush(QColor(Qt.GlobalColor.red)))
            elif owner == 2:
                item.setBrush(QBrush(QColor(Qt.GlobalColor.blue)))
            else:
                item.setBrush(QBrush(QColor(Qt.GlobalColor.lightGray)))

    def mousePressEvent(self, event):
        pos = self.mapToScene(event.pos())
        item = self.scene.itemAt(pos, self.transform())
        if isinstance(item, QGraphicsPolygonItem):
            x = int(item.data(0))
            y = int(item.data(1))
            self.hexClicked.emit(x, y)
        super().mousePressEvent(event)

    def _centerFor(self, x, y) -> QPointF:
        r = self.radius
        w = math.sqrt(3) * r
        h = 2 * r
        xOffset = w * (x + 0.5 * y)
        yOffset = (3 / 4) * h * y
        return QPointF(xOffset, yOffset)

    def _hexPolygon(self, center: QPointF, r: float) -> QPolygonF:
        points = []
        for i in range(6):
            angle = math.radians(60 * i - 30)
            px = center.x() + r * math.cos(angle)
            py = center.y() + r * math.sin(angle)
            points.append(QPointF(px, py))
        return QPolygonF(points)

    def _edge_pen(self, x: int, y: int) -> QPen:
        n = self.size - 1
        on_q = x == 0 or x == n
        on_r = y == 0 or y == n

        pen = QPen()
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)

        if on_q and on_r:
            pen.setColor(QColor(Qt.GlobalColor.darkMagenta))
            pen.setWidthF(3.5)
        elif on_q:
            pen.setColor(QColor(Qt.GlobalColor.darkRed))
            pen.setWidthF(3.5)
        elif on_r:
            pen.setColor(QColor(Qt.GlobalColor.darkBlue))
            pen.setWidthF(3.5)
        else:
            pen.setColor(QColor(Qt.GlobalColor.darkGray))
            pen.setWidthF(1.0)

        pen.setCosmetic(True)
        return pen

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QComboBox, QSpinBox,
)

from hexengine.hexEngine import HexEngine
from hexengine.model import MoveRequest, Move
from ui.HexBoardWidget import HexBoardWidget
from util.FileStorageRespository import FileStorageRepository
from util.GameService import GameService


class HexMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Hex")

        self.storage = FileStorageRepository()
        self.gameService = GameService(self.storage)

        self.state = None
        self.playerTypeById = {1: "human", 2: "human"}

        root = QWidget()
        self.setCentralWidget(root)

        layout = QHBoxLayout(root)

        self.leftPanel = QWidget()
        self.leftLayout = QVBoxLayout(self.leftPanel)
        layout.addWidget(self.leftPanel, 0)

        self.boardWidget = HexBoardWidget()
        self.boardWidget.hexClicked.connect(self.onHexClicked)
        layout.addWidget(self.boardWidget, 1)

        self._buildConfigUi()
        self._buildStatusUi()

        self._startNewGame()

    def _buildConfigUi(self):
        self.boardSizeSpin = QSpinBox()
        self.boardSizeSpin.setMinimum(3)
        self.boardSizeSpin.setMaximum(15)
        self.boardSizeSpin.setValue(7)

        self.p1TypeCombo = QComboBox()
        self.p1TypeCombo.addItems(["Player", "Bot"])

        self.p2TypeCombo = QComboBox()
        self.p2TypeCombo.addItems(["Player", "Bot"])

        self.newGameButton = QPushButton("New game")
        self.newGameButton.clicked.connect(self._startNewGame)

        self.availableGamesDropdown = QComboBox()

        self.loadGameButton = QPushButton("Load game")
        self.loadGameButton.clicked.connect(
            lambda _checked=False: self._loadGame(self.availableGamesDropdown.currentText())
        )

        self.leftLayout.addWidget(QLabel("Board size"))
        self.leftLayout.addWidget(self.boardSizeSpin)
        self.leftLayout.addWidget(QLabel("Player 1"))
        self.leftLayout.addWidget(self.p1TypeCombo)
        self.leftLayout.addWidget(QLabel("Player 2"))
        self.leftLayout.addWidget(self.p2TypeCombo)
        self.leftLayout.addWidget(self.newGameButton)
        self.leftLayout.addWidget(QLabel("Saved games"))
        self.leftLayout.addWidget(self.availableGamesDropdown)
        self.leftLayout.addWidget(self.loadGameButton)

    def _buildStatusUi(self):
        self.turnLabel = QLabel("Turn: -")
        self.winnerLabel = QLabel("Winner: -")
        self.messageLabel = QLabel("")

        self.leftLayout.addWidget(self.turnLabel)
        self.leftLayout.addWidget(self.winnerLabel)
        self.leftLayout.addWidget(self.messageLabel)

        self.leftLayout.addStretch(1)

    def _startNewGame(self, checked: bool = False):
        boardSize = int(self.boardSizeSpin.value())

        p1Type = "random" if self.p1TypeCombo.currentIndex() == 1 else "human"
        p2Type = "random" if self.p2TypeCombo.currentIndex() == 1 else "human"
        self.playerTypeById = {1: p1Type, 2: p2Type}

        self.state = self.gameService.createGame(boardSize=boardSize, players=(1, 2))

        self._populateSavedGamesCombo()
        self._refreshUi()

    def _populateSavedGamesCombo(self):
        previous = self.availableGamesDropdown.currentText()
        self.availableGamesDropdown.clear()
        for saved in self.storage.listGames():
            self.availableGamesDropdown.addItem(saved.gameId)
        idx = self.availableGamesDropdown.findText(previous)
        if idx >= 0:
            self.availableGamesDropdown.setCurrentIndex(idx)

    def _loadGame(self, gameId: str):
        self._populateSavedGamesCombo()
        game_id = (gameId or "").strip()
        if not game_id:
            self._setMessage("Choose a saved game")
            return
        loaded = self.storage.loadState(game_id)
        if loaded is None:
            self._setMessage("Game not found")
            return
        self.state = loaded
        self._refreshUi()

    def _player_types_from_ui(self) -> dict[int, str]:
        p1 = "random" if self.p1TypeCombo.currentIndex() == 1 else "human"
        p2 = "random" if self.p2TypeCombo.currentIndex() == 1 else "human"
        return {1: p1, 2: p2}

    def _onPlayerTypeChanged(self, _index: int) -> None:
        self._refreshUi()

    def onHexClicked(self, x: int, y: int):
        if not self.state:
            return

        if self.state.winner is not None:
            self._setMessage("Game ended")
            return

        try:
            req = MoveRequest(
                gameId=self.state.gameId,
                move=Move(playerId=self.state.currentPlayer, x=x, y=y)
            )
            self.state = self.gameService.processMove(req)
            self._refreshUi()
        except Exception as e:
            self._setMessage(str(e))

    def _doComputerMove(self, checked: bool = False):
        if not self.state:
            return

        if self.state.winner is not None:
            self._setMessage("Game ended")
            return

        try:
            req = HexEngine.generateRandomMove(self.state)
            self.state = self.gameService.processMove(req)
            self._refreshUi()
        except Exception as e:
            self._setMessage(str(e))

    def _refreshUi(self):
        if not self.state:
            return

        self.turnLabel.setText(f"Turn: Player {self.state.currentPlayer}")
        self.winnerLabel.setText(f"Winner: {self.state.winner if self.state.winner is not None else '-'}")
        self._setMessage("")

        if self.boardWidget is not None:
            self.boardWidget.setState(self.state)

        types = self._player_types_from_ui()
        if self.state.winner is None and types.get(self.state.currentPlayer) == "random":
            self._doComputerMove()

    def _setMessage(self, msg: str):
        self.messageLabel.setText(msg)

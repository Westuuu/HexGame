import uuid

from hexengine.hexEngine import HexEngine
from hexengine.model import MoveRequest, GameState
from util.GameStateStorage import GameStateStorage


class GameService:
    def __init__(self, storage: GameStateStorage):
        self.storage = storage

    def createGame(self, boardSize: int = 11, players: tuple[int, int] = (1, 2)) -> GameState:
        newGameId = str(uuid.uuid4())

        state = GameState(
            gameId=newGameId,
            boardSize=boardSize,
            players=players,
            currentPlayer=players[0],
            winner=None,
            moveHistory=[]
        )

        self.storage.saveState(state)
        return state

    def processMove(self, request: MoveRequest) -> GameState:
        state = self.storage.loadState(request.gameId)

        if not state:
            raise Exception("Game not found")

        HexEngine.makeMove(state, request)

        self.storage.saveState(state)

        return state

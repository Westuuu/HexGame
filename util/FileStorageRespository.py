import uuid
from pathlib import Path

from hexengine.model import GameState
from util.GameStateStorage import GameStateStorage


class FileStorageRepository(GameStateStorage):
    def __init__(self, saveDir: str = "savedGames"):
        self.saveDir = Path(saveDir)
        self.saveDir.mkdir(parents=True, exist_ok=True)

    def _getFilePath(self, gameId: str) -> Path:
        return self.saveDir / f"{gameId}.json"

    def saveState(self, state: GameState) -> None:
        filePath = self._getFilePath(state.gameId)

        json = state.model_dump_json(indent=4)

        with open(filePath, "w", encoding="utf-8") as f:
            f.write(json)

    def loadState(self, gameId: str) -> GameState:
        filePath = self._getFilePath(gameId)

        if not filePath.exists():
            return None

        with open(filePath, "r", encoding="utf-8") as f:
            json = f.read()

        return GameState.model_validate_json(json)

    def listGames(self) -> list[GameState]:
        states = []
        for path in self.saveDir.glob("*.json"):
            with open(path, "r", encoding="utf-8") as f:
                try:
                    states.append(GameState.model_validate_json(f.read()))
                except Exception:
                    pass
        return sorted(states, key=lambda s: s.gameId)

    def deleteGame(self, gameId: str) -> None:
        filePath = self._getFilePath(gameId)
        if filePath.exists():
            filePath.unlink()
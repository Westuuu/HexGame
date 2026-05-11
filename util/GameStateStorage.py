from abc import ABC, abstractmethod
from typing import Optional

from hexengine.model import GameState


class GameStateStorage(ABC):
    @abstractmethod
    def saveState(self, state: GameState) -> None:
        pass

    @abstractmethod
    def loadState(self, gameId: str) -> Optional[GameState]:
        pass

    @abstractmethod
    def listGames(self) -> list[GameState]:
        pass

    @abstractmethod
    def deleteGame(self, gameId: str) -> None:
        pass
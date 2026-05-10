from typing import Optional

from pydantic import BaseModel


class Move(BaseModel):
    playerId: int
    x: int
    y: int


class GameState(BaseModel):
    gameId: str
    boardSize: int
    players: tuple[int, int]
    currentPlayer: int
    winner: Optional[int] = None
    moveHistory: list[Move] = []

    def getBoardState(self) -> dict[tuple[int, int], int]:
        result = {}

        for move in self.moveHistory:
            key = (move.x, move.y)
            value = move.playerId

            result[key] = value

        return result


class MoveRequest(BaseModel):
    gameId: str
    move: Move

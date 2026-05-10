import random

from hexengine.hexagon import Hex
from hexengine.model import GameState, MoveRequest, Move
from collections import deque


class HexEngine:

    @staticmethod
    def makeMove(state: GameState, moveRequest: MoveRequest) -> GameState:
        if state.winner is not None:
            raise ValueError("Game is already over")

        if moveRequest.move.playerId != state.currentPlayer:
            raise ValueError("Another player's turn")

        if moveRequest.move.x not in range(state.boardSize) or moveRequest.move.y not in range(state.boardSize):
            raise ValueError("Hex is out of bounds")

        for pastMove in state.moveHistory:
            if pastMove.x == moveRequest.move.x and pastMove.y == moveRequest.move.y:
                raise ValueError("Hex already taken")

        state.moveHistory.append(moveRequest.move)
        gameEnded = HexEngine._checkWinCondition(state, moveRequest.move)

        if gameEnded:
            state.winner = moveRequest.move.playerId
        else:
            state.currentPlayer = state.players[1] if state.currentPlayer == state.players[0] else state.players[0]

        return state

    @staticmethod
    def generateRandomMove(state: GameState) -> MoveRequest:
        boardState = state.getBoardState()
        boardSize = state.boardSize

        freeHexes = []
        for x in range(boardSize):
            for y in range(boardSize):
                if (x, y) not in boardState:
                    freeHexes.append((x, y))

        if not freeHexes:
            raise ValueError("No free hexes")

        chosenX, chosenY = random.choice(freeHexes)
        return MoveRequest(
            gameId=state.gameId,
            move=Move(playerId=state.currentPlayer, x=chosenX, y=chosenY)
        )

    @staticmethod
    def _checkWinCondition(state: GameState, lastMove: Move) -> bool:
        boardState = state.getBoardState()
        boardState[(lastMove.x, lastMove.y)] = lastMove.playerId

        playerId = lastMove.playerId
        boardSize = state.boardSize

        startHex = Hex((lastMove.x, lastMove.y))

        stack = [startHex]
        visited = {startHex}

        touchesEdge1 = False
        touchesEdge2 = False

        while stack:
            currentHex = stack.pop()

            if playerId == state.players[0]:
                if currentHex.q == 0:
                    touchesEdge1 = True
                if currentHex.q == boardSize - 1:
                    touchesEdge2 = True

            elif playerId == state.players[1]:
                if currentHex.r == 0:
                    touchesEdge1 = True
                if currentHex.r == boardSize - 1:
                    touchesEdge2 = True

            if touchesEdge1 and touchesEdge2:
                return True

            for nq, nr in currentHex.neighbors():
                if 0 <= nq < boardSize and 0 <= nr < boardSize:
                    neighborHex = Hex((nq, nr))

                    if neighborHex not in visited and boardState.get((nq, nr)) == playerId:
                        visited.add(neighborHex)
                        stack.append(neighborHex)
        return False

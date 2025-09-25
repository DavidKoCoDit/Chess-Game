import warnings
warnings.filterwarnings("ignore", category=UserWarning)

import pygame as p
from Chess.Chess import ChessEngine, SmartMoveFinder

WIDTH = HEIGHT = 716
MOVE_LOG_PANEL_WIDTH = 250
MOVE_LOG_PANEL_HEIGHT = HEIGHT
DIMENSION = 8
SQ_SIZE = HEIGHT // DIMENSION
MAX_FPS = 15
IMAGES = {}
moveLogScroll = 0
newGameButton = p.Rect(WIDTH + (MOVE_LOG_PANEL_WIDTH - 160)//2, HEIGHT - 300, 160, 40)
undoButton = p.Rect(WIDTH + (MOVE_LOG_PANEL_WIDTH - 160)//2, HEIGHT - 100, 160, 40)
redoButton = p.Rect(WIDTH + (MOVE_LOG_PANEL_WIDTH - 160)//2, HEIGHT - 200, 160, 40)


def loadImages():
    pieces = ["wP", "wR", "wN", "wB", "wK", "wQ", "bP", "bR", "bN", "bB", "bK", "bQ"]
    for piece in pieces:
        IMAGES[piece] = p.transform.scale(p.image.load("Images/" + piece + ".png"), (SQ_SIZE, SQ_SIZE))

def main():
    global moveLogScroll
    redoStack = []
    p.init()
    screen = p.display.set_mode((WIDTH + MOVE_LOG_PANEL_WIDTH, HEIGHT))
    clock = p.time.Clock()
    screen.fill(p.Color("white"))
    gs = ChessEngine.GameState()
    validMoves = gs.getValidMoves()
    moveMade = False
    animate = False
    loadImages()
    running = True
    sqSelected = ()
    playerClicks = []
    gameOver = False
    playerOne = True
    playerTwo = False

    while running:
        humanTurn = (gs.whiteToMove and playerOne) or (not gs.whiteToMove and playerTwo)
        for e in p.event.get():
            if e.type == p.QUIT:
                running = False
            elif e.type == p.MOUSEBUTTONDOWN:
                mouseX, mouseY = e.pos
                if newGameButton.collidepoint(mouseX, mouseY):
                    gs = ChessEngine.GameState()
                    validMoves = gs.getValidMoves()
                    sqSelected = ()
                    playerClicks = []
                    moveMade = False
                    animate = False
                    gameOver = False
                elif undoButton.collidepoint(mouseX, mouseY):
                    if gs.moveLog:
                        redoStack.append(gs.moveLog[-1][0])
                        gs.undoMove()
                        validMoves = gs.getValidMoves()
                        moveMade = True
                        animate = False
                        gameOver = False
                elif redoButton.collidepoint(mouseX, mouseY):
                    if redoStack:
                        move = redoStack.pop()
                        gs.makeMove(move)
                        validMoves = gs.getValidMoves()
                        moveMade = True
                        animate = True
                        gameOver = False
                elif not gameOver and humanTurn:
                    location = p.mouse.get_pos()
                    col = location[0] // SQ_SIZE
                    row = location[1] // SQ_SIZE
                    if row >= 8 or col >= 8:
                        continue
                    if sqSelected == (row, col):
                        sqSelected = ()
                        playerClicks = []
                    else:
                        sqSelected = (row, col)
                        playerClicks.append(sqSelected)
                    if len(playerClicks) == 2:
                        move = ChessEngine.Move(playerClicks[0], playerClicks[1], gs.board)
                        for i in range(len(validMoves)):
                            if move == validMoves[i]:
                                gs.makeMove(validMoves[i])
                                moveMade = True
                                animate = True
                                sqSelected = ()
                                playerClicks = []
                                redoStack.clear()
                        if not moveMade:
                            playerClicks = [sqSelected]
            elif e.type == p.MOUSEWHEEL:
                if e.y > 0:
                    moveLogScroll = max(0, moveLogScroll - 1)
                elif e.y < 0:
                    maxScroll = max(0, (len(gs.moveLog) + 1) // 2 - 5)
                    moveLogScroll = min(moveLogScroll + 1, maxScroll)

        if not gameOver and not humanTurn:
            AIMove = SmartMoveFinder.findRandomMove(validMoves)
            gs.makeMove(AIMove)
            moveMade = True
            animate = True

        if moveMade:
            moveLogScroll = max(0, (len(gs.moveLog) // 2) - 15 + 1)
            if animate:
                animateMove(gs.moveLog[-1][0], screen, gs.board, clock)
            validMoves = gs.getValidMoves()
            moveMade = False
            animate = False

        drawGameState(screen, gs, validMoves, sqSelected)

        if len(validMoves) == 0:
            gameOver = True
            if gs.inCheck:
                drawText(screen, "Checkmate! " + ("Black wins" if gs.whiteToMove else "White wins"))
            else:
                drawText(screen, "Stalemate")

        clock.tick(MAX_FPS)
        p.display.flip()

def highlightSquares(screen, gs, validMoves, sqSelected):
    if sqSelected != ():
        r, c = sqSelected
        if 0 <= r < 8 and 0 <= c < 8:
            if gs.board[r][c][0] == ('w' if gs.whiteToMove else 'b'):
                s = p.Surface((SQ_SIZE, SQ_SIZE))
                s.set_alpha(100)
                s.fill(p.Color('blue'))
                screen.blit(s, (c * SQ_SIZE, r * SQ_SIZE))
                s.fill(p.Color('yellow'))
                for move in validMoves:
                    if move.startRow == r and move.startCol == c:
                        screen.blit(s, (SQ_SIZE * move.endCol, SQ_SIZE * move.endRow))

def drawGameState(screen, gs, validMoves, sqSelected):
    drawBoard(screen)
    highlightSquares(screen, gs, validMoves, sqSelected)
    drawPieces(screen, gs.board)
    drawMoveLog(screen, gs)
    drawNewGameButton(screen)
    drawUndoButton(screen)
    drawRedoButton(screen)


def drawBoard(screen):
    global colors
    colors = [p.Color("white"), p.Color("gray")]
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            color = colors[((r + c) % 2)]
            p.draw.rect(screen, color, p.Rect(c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))

def drawPieces(screen, board):
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            piece = board[r][c]
            if piece != "--":
                screen.blit(IMAGES[piece], p.Rect(c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))

def animateMove(move, screen, board, clock):
    global colors
    dR = move.endRow - move.startRow
    dC = move.endCol - move.startCol
    framesPerSquare = 10
    frameCount = (abs(dR) + abs(dC)) * framesPerSquare

    for frame in range(frameCount + 1):
        r, c = (move.startRow + dR * frame / frameCount, move.startCol + dC * frame / frameCount)
        drawBoard(screen)
        drawPieces(screen, board)
        color = colors[(move.endRow + move.endCol) % 2]
        endSquare = p.Rect(move.endCol * SQ_SIZE, move.endRow * SQ_SIZE, SQ_SIZE, SQ_SIZE)
        p.draw.rect(screen, color, endSquare)
        if move.pieceCaptured != '--':
            screen.blit(IMAGES[move.pieceCaptured], endSquare)
        screen.blit(IMAGES[move.pieceMoved], p.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))
        p.display.flip()
        clock.tick(60)

def drawText(screen, text):
    font = p.font.SysFont("Helvitca", 32, True, False)
    textObject = font.render(text, 0, p.Color('Gray'))
    textLocation = p.Rect(0, 0, WIDTH, HEIGHT).move((WIDTH / 2) - (textObject.get_width() / 2), (HEIGHT / 2) - (textObject.get_height() / 2))
    screen.blit(textObject, textLocation)
    textObject = font.render(text, 0, p.Color('Black'))
    screen.blit(textObject, textLocation.move(2, 2))

def drawMoveLog(screen, gs):
    global moveLogScroll
    upperRect = p.Rect(WIDTH, 0, MOVE_LOG_PANEL_WIDTH, MOVE_LOG_PANEL_HEIGHT // 2)
    lowerRect = p.Rect(WIDTH, MOVE_LOG_PANEL_HEIGHT // 2, MOVE_LOG_PANEL_WIDTH, MOVE_LOG_PANEL_HEIGHT // 2)
    p.draw.rect(screen, p.Color('gray25'), upperRect)
    p.draw.rect(screen, p.Color('lightgray'), lowerRect)
    p.draw.line(screen, p.Color("black"), (WIDTH, MOVE_LOG_PANEL_HEIGHT // 2),
                (WIDTH + MOVE_LOG_PANEL_WIDTH, MOVE_LOG_PANEL_HEIGHT // 2), 2)
    headerFont = p.font.SysFont("Arial", 16, True, True)
    normalFont = p.font.SysFont("Arial", 16, True, False)
    padding = 5
    lineSpacing = 22
    textY = padding
    screen.blit(headerFont.render("White", True, p.Color("lightblue")), (WIDTH + padding + 30, textY))
    screen.blit(headerFont.render("Black", True, p.Color("lightblue")), (WIDTH + padding + 110, textY))
    textY += lineSpacing

    moveLog = gs.moveLog
    movePairs = []
    for i in range(0, len(moveLog), 2):
        whiteMove = moveLog[i][0].getChessNotation()
        blackMove = moveLog[i + 1][0].getChessNotation() if i + 1 < len(moveLog) else ""
        movePairs.append((i // 2 + 1, whiteMove, blackMove))

    maxVisibleMoves = 15
    totalMoves = len(movePairs)
    visibleMoves = movePairs[moveLogScroll:moveLogScroll + maxVisibleMoves]
    moveLogScroll = max(0, min(moveLogScroll, totalMoves - maxVisibleMoves))

    for turn, white, black in visibleMoves:
        moveNumText = normalFont.render(f"{turn}.", True, p.Color("white"))
        whiteText = normalFont.render(white, True, p.Color("white"))
        blackText = normalFont.render(black, True, p.Color("white"))

        screen.blit(moveNumText, (WIDTH + padding, textY))
        screen.blit(whiteText, (WIDTH + padding + 30, textY))
        screen.blit(blackText, (WIDTH + padding + 110, textY))
        textY += lineSpacing

def drawNewGameButton(screen):
    p.draw.rect(screen, p.Color('black'), newGameButton)
    font = p.font.SysFont("Arial", 24, True)
    text = font.render("New Game", True, p.Color("white"))
    textRect = text.get_rect(center=newGameButton.center)
    screen.blit(text, textRect)

def drawUndoButton(screen):
    p.draw.rect(screen, p.Color('lightblue'), undoButton)
    font = p.font.SysFont("Arial", 24, True)
    text = font.render("Undo", True, p.Color("black"))
    textRect = text.get_rect(center=undoButton.center)
    screen.blit(text, textRect)

def drawRedoButton(screen):
    p.draw.rect(screen, p.Color('lightgreen'), redoButton)
    font = p.font.SysFont("Arial", 24, True)
    text = font.render("Redo", True, p.Color("black"))
    textRect = text.get_rect(center=redoButton.center)
    screen.blit(text, textRect)


if __name__ == '__main__':
    main()
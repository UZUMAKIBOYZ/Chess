import sys
import pygame




class Game:
    def __init__(self):
        pygame.init()

        self.root = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.screen_width, self.screen_height = pygame.display.get_window_size()
        self.clock = pygame.time.Clock()
        self.selected = None

        self.square = 700 // 8

        self.board_x = (self.root.get_width() - 700) // 2
        self.board_y = (self.root.get_height() - 700) // 2        
        self.row=0
        self.col=0
        self.turn = "w"
        # ===== CHECKMATE DISPLAY 
        self.game_over = False
        self.winner = None

        self.font = pygame.font.Font(None, 80)
                  # castling tracking
        self.white_king_moved = False
        self.black_king_moved = False

        self.white_left_rook_moved = False
        self.white_right_rook_moved = False
        self.promotion_pending = None

        self.black_left_rook_moved = False
        self.black_right_rook_moved = False           # en passant tracking
        self.en_passant_target = None
                # sound
        pygame.mixer.init()

        self.move_sound = pygame.mixer.Sound(
            "/storage/emulated/0/assets/move.wav"
        )

        self.capture_sound = pygame.mixer.Sound(
            "/storage/emulated/0/assets/capture.mp3"
        )

        self.check_sound = pygame.mixer.Sound(
            "/storage/emulated/0/assets/check.wav"
        )

        self.checkmate_sound = pygame.mixer.Sound(
            "/storage/emulated/0/assets/checkmate.wav"
        )

        # pieces
     
        self.white_pawn = pygame.image.load(
            "/storage/emulated/0/assets/white_pawn.png"
        ).convert_alpha()

        self.white_pawn = pygame.transform.scale(
            self.white_pawn,
            (self.square, self.square)
        )
        self.black_pawn = pygame.image.load(
            "/storage/emulated/0/assets/black_pawn.png"
        ).convert_alpha()

        self.black_pawn = pygame.transform.scale(
            self.black_pawn,
            (self.square, self.square)
        )
        self.white_king = pygame.image.load(
            "/storage/emulated/0/assets/white_king.png"
        ).convert_alpha()

        self.white_king = pygame.transform.scale(
            self.white_king,
            (self.square, self.square)
        )        
        self.black_king = pygame.image.load(
            "/storage/emulated/0/assets/black_king.png"
        ).convert_alpha()

        self.black_king = pygame.transform.scale(
            self.black_king,
            (self.square, self.square)
        )  
        self.black_queen = pygame.image.load(
            "/storage/emulated/0/assets/black_queen.png"
        ).convert_alpha()

        self.black_queen = pygame.transform.scale(
            self.black_queen,
            (self.square, self.square)
        )   
        self.white_queen = pygame.image.load(
            "/storage/emulated/0/assets/white_queen.png"
        ).convert_alpha()

        self.white_queen  = pygame.transform.scale(
            self.white_queen,
            (self.square, self.square)
        )
        self.black_rook = pygame.image.load(
            "/storage/emulated/0/assets/black_rook.png"
        ).convert_alpha()
        self.black_rook  = pygame.transform.scale(
            self.black_rook,
            (self.square, self.square)
        )                                           
        self.white_rook = pygame.image.load(
            "/storage/emulated/0/assets/white_rook.png"
        ).convert_alpha()

        self.white_rook  = pygame.transform.scale(
            self.white_rook,
            (self.square, self.square)
           )                                                                                                                                                                    
        self.black_horse = pygame.image.load(
            "/storage/emulated/0/assets/black_horse.png"
        ).convert_alpha()	   
        self.black_horse  = pygame.transform.scale(
            self.black_horse,
            (self.square, self.square)
        )                                           
        self.white_horse = pygame.image.load(
            "/storage/emulated/0/assets/white_horse.png"
        ).convert_alpha()

        self.white_horse  = pygame.transform.scale(
            self.white_horse,
            (self.square, self.square)
        )    
        self.black_bhop= pygame.image.load(
            "/storage/emulated/0/assets/black_bishop.png"
        ).convert_alpha()	   
        self.black_bhop  = pygame.transform.scale(
            self.black_bhop,
            (self.square, self.square)
        )                                           
        self.white_bhop = pygame.image.load(
            "/storage/emulated/0/assets/white_bishop.png"
        ).convert_alpha()

        self.white_bhop  = pygame.transform.scale(
            self.white_bhop,
            (self.square, self.square)
        )
        self.board = [
            ["br","bh","bb","bq","bk","bb","bh","br"],
            ["bp","bp","bp","bp","bp","bp","bp","bp"],
            [None] * 8,
            [None] * 8,
            [None] * 8,
            [None] * 8,
            ["wp","wp","wp","wp","wp","wp","wp","wp"],
            ["wr","wh","wb","wq","wk","wb","wh","wr"]
        ]
#valid moves
    def is_valid_move(self, old_row, old_col, new_row, new_col):
        if old_row == new_row and old_col == new_col:
            return False
        piece = self.board[old_row][old_col]

        # cannot capture your own piece
        destination = self.board[new_row][new_col]

        if destination is not None:
            if destination.startswith(piece[0]):
                return False
        piece = self.board[old_row][old_col]
        # white pawn
        if piece == "wp":
            # one square forward
            if new_col == old_col and new_row == old_row - 1:
                if self.board[new_row][new_col] is None:
                    return True

            # first move two squares
            if old_row == 6 and new_col == old_col and new_row == old_row - 2:
                if (self.board[old_row - 1][old_col] is None and
                    self.board[old_row - 2][old_col] is None):
                    return True

            # diagonal capture
            if (abs(new_col - old_col) == 1 and
                new_row == old_row - 1):
                if (self.board[new_row][new_col] is not None and
                    self.board[new_row][new_col].startswith("b")):
                    return True

            # en passant
            if (
                abs(new_col - old_col) == 1
                and new_row == old_row - 1
                and self.en_passant_target == (new_row, new_col)
            ):
                return True

        # black pawn
        elif piece == "bp":
            # one square forward
            if new_col == old_col and new_row == old_row + 1:
                if self.board[new_row][new_col] is None:
                    return True

            # first move two squares
            if old_row == 1 and new_col == old_col and new_row == old_row + 2:
                if (self.board[old_row + 1][old_col] is None and
                    self.board[old_row + 2][old_col] is None):
                    return True

            # diagonal capture
            if (abs(new_col - old_col) == 1 and
                new_row == old_row + 1):
                if (self.board[new_row][new_col] is not None and
                    self.board[new_row][new_col].startswith("w")):
                    return True

            # en passant
            if (
                abs(new_col - old_col) == 1
                and new_row == old_row + 1
                and self.en_passant_target == (new_row, new_col)
            ):
                return True
        
        # rook
        elif piece == "wr" or piece == "br":

            # horizontal move
            if old_row == new_row:
                step = 1 if new_col > old_col else -1

                for c in range(old_col + step, new_col, step):
                    if self.board[old_row][c] is not None:
                        return False

                return True

            # vertical move
            if old_col == new_col:
                step = 1 if new_row > old_row else -1

                for r in range(old_row + step, new_row, step):
                    if self.board[r][old_col] is not None:
                        return False

                return True        
        # bishop
        elif piece == "wb" or piece == "bb":

            if abs(new_row - old_row) == abs(new_col - old_col):

                row_step = 1 if new_row > old_row else -1
                col_step = 1 if new_col > old_col else -1

                r = old_row + row_step
                c = old_col + col_step

                while r != new_row and c != new_col:
                    if self.board[r][c] is not None:
                        return False

                    r += row_step
                    c += col_step

                return True        
        # queen
        elif piece == "wq" or piece == "bq":

            # horizontal
            if old_row == new_row:
                step = 1 if new_col > old_col else -1

                for c in range(old_col + step, new_col, step):
                    if self.board[old_row][c] is not None:
                        return False

                return True

            # vertical
            if old_col == new_col:
                step = 1 if new_row > old_row else -1

                for r in range(old_row + step, new_row, step):
                    if self.board[r][old_col] is not None:
                        return False

                return True

            # diagonal
            if abs(new_row - old_row) == abs(new_col - old_col):

                row_step = 1 if new_row > old_row else -1
                col_step = 1 if new_col > old_col else -1

                r = old_row + row_step
                c = old_col + col_step

                while r != new_row and c != new_col:
                    if self.board[r][c] is not None:
                        return False

                    r += row_step
                    c += col_step

                return True

        # knight
        elif piece == "wh" or piece == "bh":
            row_change = abs(new_row - old_row)
            col_change = abs(new_col - old_col)

            if (row_change == 2 and col_change == 1) or \
               (row_change == 1 and col_change == 2):
                return True
        # king
        elif piece == "wk" or piece == "bk":
            row_change = abs(new_row - old_row)
            col_change = abs(new_col - old_col)

            # normal king move
            if row_change <= 1 and col_change <= 1:
                return True

            # white castling
            if piece == "wk" and old_row == 7 and old_col == 4:

                # kingside castle: e1 -> g1
                if new_row == 7 and new_col == 6:
                    if (
                        not self.white_king_moved
                        and not self.white_right_rook_moved
                        and self.board[7][5] is None
                        and self.board[7][6] is None
                    ):
                        return True

                # queenside castle: e1 -> c1
                if new_row == 7 and new_col == 2:
                    if (
                        not self.white_king_moved
                        and not self.white_left_rook_moved
                        and self.board[7][1] is None
                        and self.board[7][2] is None
                        and self.board[7][3] is None
                    ):
                        return True

            # black castling
            if piece == "bk" and old_row == 0 and old_col == 4:

                # kingside castle: e8 -> g8
                if new_row == 0 and new_col == 6:
                    if (
                        not self.black_king_moved
                        and not self.black_right_rook_moved
                        and self.board[0][5] is None
                        and self.board[0][6] is None
                    ):
                        return True

                # queenside castle: e8 -> c8
                if new_row == 0 and new_col == 2:
                    if (
                        not self.black_king_moved
                        and not self.black_left_rook_moved
                        and self.board[0][1] is None
                        and self.board[0][2] is None
                        and self.board[0][3] is None
                    ):
                        return True

        return False

    # check if king is in danger
    def is_king_in_danger(self, color):
        king_position = None

        # find the king
        for row in range(8):
            for col in range(8):
                if self.board[row][col] == color + "k":
                    king_position = (row, col)
                    break

            if king_position is not None:
                break

        if king_position is None:
            return False

        king_row, king_col = king_position

        # check opponent pieces
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]

                if piece is None:
                    continue

                if piece.startswith(color):
                    continue

                if self.is_valid_move(
                    row,
                    col,
                    king_row,
                    king_col
                ):
                    return True

        return False

    # checkmate
    def is_checkmate(self, color):

        if not self.is_king_in_danger(color):
            return False

        # try every piece
        for old_row in range(8):
            for old_col in range(8):

                piece = self.board[old_row][old_col]

                if piece is None:
                    continue

                if not piece.startswith(color):
                    continue

                # try every possible destination
                for new_row in range(8):
                    for new_col in range(8):

                        if not self.is_valid_move(
                            old_row,
                            old_col,
                            new_row,
                            new_col
                        ):
                            continue

                        captured_piece = self.board[new_row][new_col]

                        # temporarily make the move
                        self.board[new_row][new_col] = piece
                        self.board[old_row][old_col] = None

                        still_in_danger = self.is_king_in_danger(color)

                        # undo the move
                        self.board[old_row][old_col] = piece
                        self.board[new_row][new_col] = captured_piece

                        # found a legal escape
                        if not still_in_danger:
                            return False

        return True
     # defeat text
    def draw_defeat_text(self):
        if self.game_over:

            if self.winner == "STALEMATE":
                text = self.font.render(
                    "STALEMATE",
                    True,
                    (255, 255, 0)
                )
            else:
                text = self.font.render(
                    self.winner + " DEFEATED",
                    True,
                    (255, 0, 0)
                )

            text_rect = text.get_rect(
                center=(350, 350)
            )

            self.root.blit(text, text_rect)
      # check stalemate
    def is_stalemate(self, color):

        
        if self.is_king_in_danger(color):
            return False

        # try every piece
        for old_row in range(8):
            for old_col in range(8):

                piece = self.board[old_row][old_col]

                if piece is None:
                    continue

                if not piece.startswith(color):
                    continue

                # try every possible destination
                for new_row in range(8):
                    for new_col in range(8):

                        if not self.is_valid_move(
                            old_row,
                            old_col,
                            new_row,
                            new_col
                        ):
                            continue

                        captured_piece = self.board[new_row][new_col]

                        # temporarily make the move
                        self.board[new_row][new_col] = piece
                        self.board[old_row][old_col] = None

                        still_in_danger = self.is_king_in_danger(color)

                        # undo the move
                        self.board[old_row][old_col] = piece
                        self.board[new_row][new_col] = captured_piece

                        # found a legal move
                        if not still_in_danger:
                            return False

        return True 
    def draw_promotion_menu(self):
        if self.promotion_pending is None:
            return

        row, col, color = self.promotion_pending

        x = self.board_x + col * self.square
        y = self.board_y + row * self.square

        pygame.draw.rect(
            self.root,
            (30, 30, 30),
            (x, y, self.square, self.square * 4)
        )

        pygame.draw.rect(
            self.root,
            (220, 220, 220),
            (x, y, self.square, self.square * 4),
            2
        )
        choices = ["q", "r", "b", "h"]

        for i, choice in enumerate(choices):

            piece_y = y + i * self.square

            if color == "w":
                if choice == "q":
                    image = self.white_queen
                elif choice == "r":
                    image = self.white_rook
                elif choice == "b":
                    image = self.white_bhop
                else:
                    image = self.white_horse

            else:
                if choice == "q":
                    image = self.black_queen
                elif choice == "r":
                    image = self.black_rook
                elif choice == "b":
                    image = self.black_bhop
                else:
                    image = self.black_horse

            self.root.blit(
                image,
                (x, piece_y)
            )
    def handle_promotion_click(self, mouse_x, mouse_y):
        if self.promotion_pending is None:
            return

        row, col, color = self.promotion_pending

        x = self.board_x + col * self.square
        y = self.board_y + row * self.square

       
        choice = (mouse_y - y) // self.square

        if x <= mouse_x < x + self.square and 0 <= choice < 4:

            choices = ["q", "r", "b", "h"]

            selected_piece = choices[choice]

            self.board[row][col] = color + selected_piece

            self.promotion_pending = None 
    def draw_legal_moves(self):
        if self.selected is None:
            return

        old_row, old_col = self.selected
        piece = self.board[old_row][old_col]

        if piece is None:
            return

        for new_row in range(8):
            for new_col in range(8):

                if not self.is_valid_move(
                    old_row,
                    old_col,
                    new_row,
                    new_col
                ):
                    continue

                captured_piece = self.board[new_row][new_col]

                self.board[new_row][new_col] = piece
                self.board[old_row][old_col] = None

                still_in_danger = self.is_king_in_danger(self.turn)

                self.board[old_row][old_col] = piece
                self.board[new_row][new_col] = captured_piece

                if still_in_danger:
                    continue

                x = (
                    self.board_x
                    + new_col * self.square
                    + self.square // 2
                )

                y = (
                    self.board_y
                    + new_row * self.square
                    + self.square // 2
                )

                if captured_piece is not None:
                    pygame.draw.circle(
                        self.root,
                        (100, 100, 100),
                        (x, y),
                        self.square // 2 - 8,
                        5
                    )
                else:
                    pygame.draw.circle(
                        self.root,
                        (100, 100, 100),
                        (x, y),
                        10
                    )                                                           
  # main loop               
    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                # movement logic
                if event.type == pygame.MOUSEBUTTONDOWN and not self.game_over:
                    mouse_x, mouse_y = pygame.mouse.get_pos()

                    if self.promotion_pending is not None:
                        self.handle_promotion_click(mouse_x, mouse_y)
                        continue

                    col = (mouse_x - self.board_x) // self.square
                    row = (mouse_y - self.board_y) // self.square                                  

                    if self.selected is None:
                        piece = self.board[row][col]

                        if piece is not None and piece.startswith(self.turn):
                            self.selected = (row, col)

                    else:
                        old_row, old_col = self.selected

                        if self.is_valid_move(
                            old_row,
                            old_col,
                            row,
                            col
                        ):
                            piece = self.board[old_row][old_col]
                            captured_piece = self.board[row][col]

                            # make the move temporarily
                            self.board[row][col] = piece
                            self.board[old_row][old_col] = None

                            # check if our own emperor is in danger
                            if self.is_king_in_danger(self.turn):
                                # undo the move
                                self.board[old_row][old_col] = piece
                                self.board[row][col] = captured_piece

                            else:
                                # move is legal
                                # sound
                                if captured_piece is not None:
                                    self.capture_sound.play()
                                else:
                                    self.move_sound.play()                                
                                # remember previous en passant target
                                old_en_passant_target = self.en_passant_target

                                # reset en passant target
                                self.en_passant_target = None

                                # en passant capture
                                if (
                                    piece == "wp"
                                    and (row, col) == old_en_passant_target
                                ):
                                    self.board[row + 1][col] = None

                                elif (
                                    piece == "bp"
                                    and (row, col) == old_en_passant_target
                                ):
                                    self.board[row - 1][col] = None

                                # create new en passant target
                                if piece == "wp" and old_row == 6 and row == 4:
                                    self.en_passant_target = (5, col)

                                elif piece == "bp" and old_row == 1 and row == 3:
                                    self.en_passant_target = (2, col)     
                                # castling: move rook

                                # white kingside
                                if piece == "wk" and old_row == 7 and old_col == 4 \
                                        and row == 7 and col == 6:
                                    self.board[7][5] = self.board[7][7]
                                    self.board[7][7] = None

                                # white queenside
                                elif piece == "wk" and old_row == 7 and old_col == 4 \
                                        and row == 7 and col == 2:
                                    self.board[7][3] = self.board[7][0]
                                    self.board[7][0] = None

                                # black kingside
                                elif piece == "bk" and old_row == 0 and old_col == 4 \
                                        and row == 0 and col == 6:
                                    self.board[0][5] = self.board[0][7]
                                    self.board[0][7] = None

                                # black queenside
                                elif piece == "bk" and old_row == 0 and old_col == 4 \
                                        and row == 0 and col == 2:
                                    self.board[0][3] = self.board[0][0]
                                    self.board[0][0] = None
                                                            # pawn promotion
                                if piece == "wp" and row == 0:
                                    self.promotion_pending = (row, col, "w")

                                elif piece == "bp" and row == 7:
                                    self.promotion_pending = (row, col, "b")

                                # change turn
                                if self.turn == "w":
                                    self.turn = "b"
                                else:
                                    self.turn = "w"

                                # checkmate
                                if self.is_checkmate(self.turn):
                                    self.game_over = True

                                    if self.turn == "w":
                                        self.winner = "WHITE"
                                    else:
                                        self.winner = "BLACK"

                                # stalemate
                                elif self.is_stalemate(self.turn):
                                    self.game_over = True
                                    self.winner = "STALEMATE" 

                        self.selected = None   
            # draws board
            self.root.fill((0, 0, 0))

            for row in range(8):
                for col in range(8):
                    x = self.board_x + col * self.square
                    y = self.board_y + row * self.square

                    color = (255, 255, 255) if (row + col) % 2 == 0 else (0, 128, 0)

                    pygame.draw.rect(
                        self.root,
                        color,
                        (x, y, self.square, self.square)
                    )
            # show the emperor in danger
            if self.is_king_in_danger("w"):
                for row in range(8):
                    for col in range(8):
                        if self.board[row][col] == "wk":
                            pygame.draw.rect(
                                self.root,
                                (255, 0, 0),
                                (
                                    self.board_x + col * self.square,
self.board_y + row * self.square,
                                    self.square,
                                    self.square
                                ),
                                5
                            )

            if self.is_king_in_danger("b"):
                for row in range(8):
                    for col in range(8):
                        if self.board[row][col] == "bk":
                            pygame.draw.rect(
                                self.root,
                                (255, 0, 0),
                                (
                                    self.board_x + col * self.square,
self.board_y + row * self.square,
                                    self.square,
                                    self.square
                                ),
                                5
                            )    

            # highlight selected square
            if self.selected is not None:
                row, col = self.selected

                pygame.draw.rect(
                    self.root,
                    (255, 0, 0),
                    (
                        self.board_x + col * self.square,
                        self.board_y + row * self.square,
                        self.square,
                        self.square
                    ),
                    3
                )

            # show legal moves
            self.draw_legal_moves()

           
#piece display            
            for row in range(8):
                for col in range(8):
                    piece = self.board[row][col]

                    if piece is None:
                        continue

                    if piece == "wp":
                        image = self.white_pawn
                    elif piece == "bp":
                        image = self.black_pawn
                    elif piece == "wk":
                        image = self.white_king
                    elif piece == "bk":
                        image = self.black_king
                    elif piece == "wq":
                        image = self.white_queen
                    elif piece == "bq":
                        image = self.black_queen
                    elif piece == "wr":
                        image = self.white_rook
                    elif piece == "br":
                        image = self.black_rook
                    elif piece == "wh":
                        image = self.white_horse
                    elif piece == "bh":
                        image = self.black_horse
                    elif piece == "wb":
                        image = self.white_bhop
                    elif piece == "bb":
                        image = self.black_bhop

                    self.root.blit(
                        image,
                        (
                            self.board_x + col * self.square,
                            self.board_y + row * self.square
                        )
                    )                    
            self.draw_defeat_text()
            self.draw_promotion_menu()

            pygame.display.update()            
                                                                
            
Game().run()
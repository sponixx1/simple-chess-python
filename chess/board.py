# Simple chess board and move generation (no castling / no en-passant)
# - Pieces: P N B R Q K uppercase = White, lowercase = Black
# - Board is 8x8 list-of-lists, row 0 == rank 8, row 7 == rank 1
# - Moves given as (r_from,c_from) -> (r_to,c_to) or algebraic 'e2e4'
from copy import deepcopy

class Board:
    def __init__(self):
        self.reset()

    def reset(self):
        self.board = [
            list("rnbqkbnr"),
            list("pppppppp"),
            list("........"),
            list("........"),
            list("........"),
            list("........"),
            list("PPPPPPPP"),
            list("RNBQKBNR"),
        ]
        # track turn: 'w' or 'b'
        self.turn = 'w'
        # halfmove clock / fullmove number not required for play demo
        # TODO: add castling rights and en-passant state if you extend
        self.move_stack = []

    def clone(self):
        return deepcopy(self)

    # Utilities
    def in_bounds(self, r, c):
        return 0 <= r < 8 and 0 <= c < 8

    def piece_at(self, r, c):
        return self.board[r][c]

    def is_white(self, ch):
        return ch.isupper()

    def is_black(self, ch):
        return ch.islower()

    def is_empty(self, r, c):
        return self.board[r][c] == '.'

    def find_king(self, color):
        target = 'K' if color == 'w' else 'k'
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == target:
                    return (r, c)
        return None

    # coordinate conversions
    def square_to_coords(self, sq):
        sq = sq.strip()
        if len(sq) != 2:
            raise ValueError("Square must be like e2")
        file = sq[0]
        rank = sq[1]
        c = ord(file) - ord('a')
        r = 8 - int(rank)
        return (r, c)

    def coords_to_square(self, r, c):
        return chr(ord('a') + c) + str(8 - r)

    # printing
    def print_board(self):
        for r in range(8):
            print(8 - r, ' '.join(self.board[r]))
        print("  a b c d e f g h")
        print("Turn:", "White" if self.turn == 'w' else "Black")

    # Attack generation (used for check detection)
    def attacks_from(self, r, c):
        attacks = []
        piece = self.board[r][c]
        if piece == '.' : 
            return attacks
        color = 'w' if piece.isupper() else 'b'
        p = piece.upper()
        if p == 'P':
            dir = -1 if color == 'w' else 1
            for dc in (-1, 1):
                r2, c2 = r + dir, c + dc
                if self.in_bounds(r2, c2):
                    attacks.append((r2, c2))
        elif p == 'N':
            for dr,dc in [(2,1),(1,2),(-1,2),(-2,1),(-2,-1),(-1,-2),(1,-2),(2,-1)]:
                r2,c2 = r+dr, c+dc
                if self.in_bounds(r2,c2): attacks.append((r2,c2))
        elif p in ('B','R','Q'):
            directions = []
            if p in ('B','Q'):
                directions += [(-1,-1),(-1,1),(1,-1),(1,1)]
            if p in ('R','Q'):
                directions += [(-1,0),(1,0),(0,-1),(0,1)]
            for dr,dc in directions:
                r2,c2 = r+dr, c+dc
                while self.in_bounds(r2,c2):
                    attacks.append((r2,c2))
                    if not self.is_empty(r2,c2):
                        break
                    r2 += dr; c2 += dc
        elif p == 'K':
            for dr in (-1,0,1):
                for dc in (-1,0,1):
                    if dr==0 and dc==0: continue
                    r2,c2 = r+dr, c+dc
                    if self.in_bounds(r2,c2): attacks.append((r2,c2))
        return attacks

    # Generate all pseudo-legal moves (may leave own king in check)
    def pseudo_moves_from(self, r, c):
        moves = []
        piece = self.board[r][c]
        if piece == '.': return moves
        color = 'w' if piece.isupper() else 'b'
        p = piece.upper()
        def add_if(r2,c2):
            if not self.in_bounds(r2,c2): return
            dest = self.board[r2][c2]
            if dest == '.' or (dest.isupper() != piece.isupper()):
                moves.append((r2,c2))
        if p == 'P':
            dir = -1 if color == 'w' else 1
            # forward 1
            r1, c1 = r + dir, c
            if self.in_bounds(r1,c1) and self.is_empty(r1,c1):
                moves.append((r1,c1))
                # forward 2 from starting rank
                start_rank = 6 if color == 'w' else 1
                r2 = r + 2*dir
                if r == start_rank and self.is_empty(r2,c1):
                    moves.append((r2,c1))
            # captures
            for dc in (-1,1):
                ra, ca = r + dir, c + dc
                if self.in_bounds(ra, ca):
                    d = self.board[ra][ca]
                    if d != '.' and (d.isupper() != piece.isupper()):
                        moves.append((ra,ca))
            # TODO: en-passant
        elif p == 'N':
            for dr,dc in [(2,1),(1,2),(-1,2),(-2,1),(-2,-1),(-1,-2),(1,-2),(2,-1)]:
                add_if(r+dr, c+dc)
        elif p in ('B','R','Q'):
            directions = []
            if p in ('B','Q'):
                directions += [(-1,-1),(-1,1),(1,-1),(1,1)]
            if p in ('R','Q'):
                directions += [(-1,0),(1,0),(0,-1),(0,1)]
            for dr,dc in directions:
                r2,c2 = r+dr, c+dc
                while self.in_bounds(r2,c2):
                    dest = self.board[r2][c2]
                    if dest == '.':
                        moves.append((r2,c2))
                    else:
                        if dest.isupper() != piece.isupper():
                            moves.append((r2,c2))
                        break
                    r2 += dr; c2 += dc
        elif p == 'K':
            for dr in (-1,0,1):
                for dc in (-1,0,1):
                    if dr==0 and dc==0: continue
                    add_if(r+dr, c+dc)
            # TODO: castling
        return moves

    # Make a move (r1,c1)->(r2,c2). promotion_piece like 'Q' or 'q' optional.
    def make_move(self, r1, c1, r2, c2, promotion=None):
        piece = self.board[r1][c1]
        captured = self.board[r2][c2]
        self.move_stack.append((r1,c1,r2,c2,piece,captured,self.turn))
        # move piece
        self.board[r2][c2] = piece
        self.board[r1][c1] = '.'
        # promotion
        if piece.upper() == 'P':
            if (self.is_white(piece) and r2 == 0) or (self.is_black(piece) and r2 == 7):
                if promotion:
                    self.board[r2][c2] = promotion
                else:
                    # default promote to queen of same color
                    self.board[r2][c2] = 'Q' if piece.isupper() else 'q'
        # switch turn
        self.turn = 'b' if self.turn == 'w' else 'w'

    def undo_move(self):
        if not self.move_stack:
            return
        r1,c1,r2,c2,piece,captured,turn = self.move_stack.pop()
        self.board[r1][c1] = piece
        self.board[r2][c2] = captured
        self.turn = turn

    def is_in_check(self, color):
        king_pos = self.find_king(color)
        if king_pos is None:
            # no king -> treat as check
            return True
        kr,kc = king_pos
        # scan opponent pieces and see if any attacks king square
        opponent_color = 'b' if color == 'w' else 'w'
        for r in range(8):
            for c in range(8):
                ch = self.board[r][c]
                if ch == '.': continue
                if (opponent_color == 'w' and ch.isupper()) or (opponent_color == 'b' and ch.islower()):
                    attacks = self.attacks_from(r,c)
                    if (kr,kc) in attacks:
                        # For pawns, attacks_from already uses diagonal squares
                        return True
        return False

    # Return list of legal moves for color: list of tuples ((r1,c1),(r2,c2), promotion_optional)
    def legal_moves(self, color):
        moves = []
        for r in range(8):
            for c in range(8):
                ch = self.board[r][c]
                if ch == '.': continue
                if (color=='w' and ch.isupper()) or (color=='b' and ch.islower()):
                    for (r2,c2) in self.pseudo_moves_from(r,c):
                        # simulate
                        captured = self.board[r2][c2]
                        piece = ch
                        # Handle promotions: if pawn moves to last rank, generate promotion variants
                        if piece.upper() == 'P' and (r2 == 0 or r2 == 7):
                            for prom in ['Q','R','B','N']:
                                prom_piece = prom if piece.isupper() else prom.lower()
                                self.make_move(r,c,r2,c2,prom_piece)
                                if not self.is_in_check(color):
                                    moves.append(((r,c),(r2,c2),prom_piece))
                                self.undo_move()
                        else:
                            self.make_move(r,c,r2,c2)
                            if not self.is_in_check(color):
                                moves.append(((r,c),(r2,c2),None))
                            self.undo_move()
        return moves

    # Parse a move string like "e2e4" or "e7 e5" into coords
    def parse_move_str(self, s):
        s = s.replace('-', '').replace(' ', '').strip()
        if len(s) < 4:
            raise ValueError("Move must be like e2e4")
        from_sq = s[0:2]
        to_sq = s[2:4]
        r1,c1 = self.square_to_coords(from_sq)
        r2,c2 = self.square_to_coords(to_sq)
        promotion = None
        if len(s) > 4:
            promotion = s[4].upper()
            if self.turn == 'b': promotion = promotion.lower()
        return (r1,c1,r2,c2,promotion)
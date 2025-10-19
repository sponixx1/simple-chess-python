# Simple console chess front-end using Board from board.py
# Run: python main.py
from board import Board

def pretty_move_str(move):
    (r1,c1),(r2,c2),prom = move
    b = Board()  # just for coords conversion; could refactor
    from_sq = b.coords_to_square(r1,c1)
    to_sq = b.coords_to_square(r2,c2)
    if prom:
        return f"{from_sq}{to_sq}={prom.upper()}"
    return f"{from_sq}{to_sq}"

def main():
    board = Board()
    print("Simple Python Chess (console). Enter moves like e2e4 or 'quit'.")
    board.print_board()
    while True:
        color = 'White' if board.turn == 'w' else 'Black'
        # generate legal moves for display optionally
        legal = board.legal_moves(board.turn)
        if not legal:
            if board.is_in_check(board.turn):
                print(f"Checkmate! { 'Black' if board.turn == 'w' else 'White' } wins.")
            else:
                print("Stalemate!")
            break

        move_input = input(f"{color} to move: ").strip()
        if move_input.lower() in ('quit','exit'):
            print("Goodbye.")
            break
        if move_input.lower() in ('help','?'):
            print("Enter moves like e2e4. Promotions: e7e8q or e7e8Q. Type 'legal' to list legal moves.")
            continue
        if move_input.lower() == 'legal':
            print("Legal moves (sample):")
            for m in legal[:200]:
                (r1,c1),(r2,c2),prom = m
                print(board.coords_to_square(r1,c1) + board.coords_to_square(r2,c2) + (("=" + prom.upper()) if prom else ""))
            continue

        try:
            r1,c1,r2,c2,prom = board.parse_move_str(move_input)
        except Exception as e:
            print("Bad input:", e)
            continue

        # Check if requested move is among legal moves
        matched = None
        for m in legal:
            (mr1,mc1),(mr2,mc2),mprom = m
            if mr1==r1 and mc1==c1 and mr2==r2 and mc2==c2:
                # if promotion present, must match or supply any (we accept default None promotions where code picks queen)
                if mprom is None or prom is None or mprom.upper() == prom.upper() or mprom.lower() == (prom.lower() if prom else None):
                    matched = m
                    break
        if not matched:
            print("Illegal move. Type 'legal' to list legal moves.")
            continue

        # perform move
        (mr1,mc1),(mr2,mc2),mprom = matched
        # if promotion provided by user, prefer that
        if prom:
            prom_piece = prom if board.turn == 'w' else prom.lower()
            board.make_move(mr1,mc1,mr2,mc2,prom_piece)
        else:
            board.make_move(mr1,mc1,mr2,mc2,mprom)
        board.print_board()

if __name__ == "__main__":
    main()
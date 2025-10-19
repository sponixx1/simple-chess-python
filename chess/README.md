```markdown
# Simple Python Chess (console)

This is a small starter implementation of chess in Python.

Features:
- Text-based playable chess
- Full move generation for all pieces
- Check detection and filtering of legal moves
- Pawn promotion (auto queen or choose promotion with suffix e.g. e7e8q)
- Checkmate and stalemate detection

Missing / TODO:
- Castling (king + rook move and castling rights)
- En-passant
- Fifty-move rule, repetition or full PGN/clock support
- AI / GUI

How to run:
1. Install Python 3.8+
2. Run: `python main.py`
3. Enter moves in the form `e2e4`. Promotions: `e7e8q` to promote to queen/rook/bishop/knight.
4. Use `legal` to show all legal moves and `help` for instructions.

Next steps you can try:
- Implement castling and en-passant.
- Add a simple AI using minimax + alpha-beta.
- Integrate with `python-chess` for advanced features or use `pygame` for a graphical UI.

If you want, I can:
- Add castling/en-passant to this code.
- Add a basic minimax AI.
- Show how to use python-chess with a Pygame GUI for a quick, polished result.
```
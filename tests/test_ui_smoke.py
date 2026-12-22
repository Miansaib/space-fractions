"""Smoke test for the tkinter UI (skipped when no display is available).

Creates the app with a temporary database and a withdrawn window, shows every
screen once, then destroys it -- without calling mainloop().
"""

import os
import tempfile

import pytest


@pytest.fixture
def app_and_db():
    tk = pytest.importorskip("tkinter")
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"tkinter cannot open a display: {exc}")

    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    from space_fractions.ui.app import SpaceFractionsApp
    app = SpaceFractionsApp(db_path=db_path, root=root)
    root.withdraw()
    yield app, db_path

    try:
        app.quit_app()
    except Exception:
        pass
    try:
        os.remove(db_path)
    except OSError:
        pass


def test_show_every_screen(app_and_db):
    app, _ = app_and_db
    app.show_intro()
    app.show_menu()
    app.show_help()
    app.show_admin()
    app.start_game()
    app.show_score()
    app.show_menu()
    app.root.update_idletasks()


def test_game_screen_flow(app_and_db):
    app, _ = app_and_db
    app.show_intro()
    app.start_game()
    screen = app._screen
    # The game screen should present a current question.
    assert app._game.current_question() is not None
    app.root.update_idletasks()


def test_app_destroyed(app_and_db):
    app, _ = app_and_db
    app.show_menu()
    app.root.update_idletasks()

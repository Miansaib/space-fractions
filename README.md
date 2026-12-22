# Space Fractions

A desktop learning tool that helps sixth-grade students practise fractions
(equivalent fractions, simplifying, comparing and adding). The original
specification described a web/microservice system; this project delivers the
same logical architecture as a **Python 3.10+ desktop application** using only
the standard library (`tkinter` for the UI, `sqlite3` for storage) plus
`pytest` for tests.

## Running

```
python main.py
```

This opens the game window on the intro screen. Navigate via the main menu:

- **Play Game** — answer fraction questions; correct answers show in green,
  wrong answers in red.
- **View Help** — how to play.
- **View Score** — shown at the end automatically, or from the menu if a game
  is in progress.
- **Admin** — add/edit/delete questions behind an admin PIN (default `1234`).

The questions database is stored in a per-user data folder (created on first
run): `%APPDATA%\SpaceFractions\space_fractions.db` on Windows and
`~/.space_fractions/space_fractions.db` elsewhere. Set `SPACE_FRACTIONS_DB` to
override this path:

```
SPACE_FRACTIONS_DB=/path/to/game.db python main.py
```

## Testing

```
python -m pytest -q
```

All non-UI logic is tested headlessly. The UI smoke test
(`tests/test_ui_smoke.py`) builds the app with a withdrawn window, shows every
screen, and destroys it **without** calling `mainloop()`; it is skipped with
`pytest.skip` if tkinter cannot open a display.

## Component-to-module mapping

| Component (spec)     | Python package / module                                |
|----------------------|--------------------------------------------------------|
| GameComponent        | `space_fractions/game/` (`game.py`, `states.py`)       |
| QuestionComponent    | `space_fractions/questions/` (`models.py`, `repository.py`, `seed.py`) |
| UserComponent        | `space_fractions/users/` (`user.py`)                   |
| AdminComponent       | `space_fractions/admin/` (`admin.py`, `security.py`)   |
| UI (intro movie/menu/screens) | `space_fractions/ui/` (`app.py`, `intro_screen.py`, `menu_screen.py`, `help_screen.py`, `game_screen.py`, `score_screen.py`, `admin_screen.py`) |
| Entry point          | `main.py`                                              |

The UI imports the logic, never the reverse.

## Traceability table

| Requirement / use case | Module(s)                          | Test(s)                                          |
|------------------------|------------------------------------|--------------------------------------------------|
| FR-1 Play game         | `game/game.py`, `ui/game_screen.py`| `tests/test_game.py`, `tests/test_state_machine.py` |
| Use case Play Game     | `game/game.py`, `questions/models.py` | `tests/test_game.py`, `tests/test_models.py` |
| Use case View Score    | `game/game.py`, `ui/score_screen.py` | `tests/test_game.py` (score/`calculate_score_message`) |
| Use case View Help     | `ui/help_screen.py`                | `tests/test_ui_smoke.py` (`test_show_every_screen`) |
| Use case Update Questions | `admin/admin.py`, `ui/admin_screen.py` | `tests/test_admin.py` |
| State Diagram (Playing/Paused/GameOver) | `game/states.py` | `tests/test_state_machine.py` |
| Activity flow (game over → calculate score → display score) | `game/game.py`, `ui/score_screen.py` | `tests/test_game.py` |
| ASR-1 data durability  | `questions/repository.py`          | `tests/test_repository.py` |
| ASR-2 security (admin PIN salted hash) | `admin/security.py` | `tests/test_admin.py` |
| NFR-1 performance (responsive input) | standard library, in-process logic | covered indirectly by unit tests |

## Deviations from the specification

The original document specifies a **web-based microservice architecture**
(Node.js, Express, PostgreSQL, Redis, RabbitMQ, Elasticsearch, OAuth2,
Kubernetes, cloud deployment). By explicit project-owner decision this is
replaced with a **desktop application in Python 3.10+** using only the standard
library:

- `tkinter` replaces the intro movie (animated title on a Canvas) and the web UI.
- `sqlite3` replaces PostgreSQL (data durability ASR-1 is still satisfied by
  persistent, transactional storage).
- The four components (`Game`, `Questions`, `Users`, `Admin`) are preserved as
  Python subpackages that talk through small, explicit interfaces, mirroring the
  component and sequence diagrams.
- `pytest` is the only dependency (for tests).

Reasons: the target platform chosen by the project owner is a desktop app with
no third-party runtime dependencies; this keeps the deployment simple and
portable while retaining the requested behaviour and component boundaries.

## Specification issues

The following consistency issues were reported in the specification and are
handled as described:

1. **ASR-2 has no traceability row.** — ASR-2 (security) is now implemented by
   the salted-hash admin PIN (`admin/security.py`) and covered by
   `tests/test_admin.py`.
2. **ASR-1 names `sql/question_ddl.sql` not in the deliverables list.** — The
   question schema is embedded in `questions/repository.py` (`_SCHEMA`) and
   tested by `tests/test_repository.py`.
3. **`AdminComponent` appears in the component diagram but is undocumented.** —
   Documented and implemented in `space_fractions/admin/`.
4. **Use cases `View Score`, `Update Questions`, `View Help` lack requirements.** —
   Implemented as concrete screens/logic and traced to tests (see table).
5. **`QuestionComponent` and `UserComponent` have no detailed design sections.** —
   Documented above (module mapping) and implemented in `questions/` and
   `users/`.
6. **SLO 99.99% implies a 0.01% error budget, not 1%.** — The 1% figure is
   arithmetic-only and irrelevant to a desktop app; noted here as a spec error
   rather than carried into the implementation.
7. **Empty cells in the testing_strategy table.** — Testing is actualised as the
   pytest suite in `tests/` rather than an empty strategy matrix.
8. **`internal.proto`, `openapi.yaml`, `k8s/...`, `sql/game_ddl.sql`,
   `traceability_matrix.csv` deliverables.** — These web/microservice artifacts
   are not applicable to the desktop target; their logical content (API/flow and
   traceability) is captured in the modules and the README traceability table.

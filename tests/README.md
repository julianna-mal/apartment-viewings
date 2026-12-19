# Automated tests

Run from the repository root with `python3 -m unittest discover -s tests -v`.

The tests use temporary SQLite databases and a fixed UTC clock. They do not change the demo database.

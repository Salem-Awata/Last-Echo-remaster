# LAST ECHO bug log

Issues are recorded with reproduction details as they are verified.

## B001 — Web entry point launches the old prototype

Severity: high. Running main.py opened the older tile editor rather than the
current game. Reproduce with python main.py or a Pygbag build.
Fixed by making main.py start the async game. The old source is preserved in
legacy/main_prototype.py. Verify with a desktop startup and a web build.

The desktop virtual environment was included in a direct Windows Pygbag pack.
That attempt was stopped. A temporary pygbag.ini created during the attempt
was removed because its exclusions did not prevent the problem. The
tools/build_web.py staging script copies only runtime modules and selected
assets. Its Pygbag build completed successfully. Browser execution has not
been checked.

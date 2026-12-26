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

## B002 — Transition could adopt the old map

Severity: high. If the shop closed on a long frame before map preparation
finished, the next wave could start on the old map. The transition now waits
for a prepared map. Reproduce in test_transitions.py.

## B003 — Repair charges less than the price shown

Status: fixed. Severity: medium. In Steel mode the Repair card showed
shop_price(3), which grows by wave (15 at wave 1, 20 at 5, 26 at 10, 38 at 20),
but purchase() called rewards.buy("heal"), which always charged 15. Reproduce by
buying Repair at wave 10. Salem chose the shown price on 26 December 2026, so
Repair now charges shop_price(3). Prices with Steel off are unchanged. Covered by
test_repair_charges_the_shown_price in test_steel_cards.py.

# Current limitations

The directional Blind Hunter melee attack and its F1 hitbox are implemented.
The full combat bot, specialized enemy behavior, complete animation states,
and full balance pass are not implemented or verified.
The visual door state is not a physical lock. Browser execution and manual
feel, overlap and flicker checks remain open. The staged Pygbag build succeeds.

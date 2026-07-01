# Constraint deck
#
# One constraint per line. Lines beginning with # are ignored by draw.sh.
# NOTE: blank lines are NOT auto-ignored unless draw.sh strips them, so this
# file uses lone "#" lines as spacers instead of empty lines. If you edit by
# hand, keep that habit or add a blank-line skip to draw.sh.
#
# Each constraint opens a different corner of solution-space. Keep them
# orthogonal so a random draw forces genuine divergence. The section headers
# below are just comments grouping constraints by axis; flatten them if you
# prefer a single list.
# Add your own. Remove ones you hate. The deck is YOURS, not the agent's.
#
# --- Conservation: shrink along distinct units (functions / files / lines) ---
One in, one out: every function you add removes an existing one.
Create no new files; every change edits something that already exists.
The next change must remove more lines than it adds.
No new dependencies. Stdlib only.
#
# --- Attention: what to point the session at ---
Touch only the file that has gone longest without a change.
Improve the part of the project you understand least.
Fix the oldest thing that still annoys you.
Tooling only this session. Ship no user-facing feature.
Build the next feature only from data already in the repo.
#
# --- Process: order of operations ---
Write the commit message first; the code must earn it.
Open by deleting something; decide what to build after.
Ship at the halfway mark, then spend the rest only removing.
Tests may only be added or deleted whole, never edited.
#
# --- Structure: shape and coupling ---
All state lives in a single flat data structure.
No file may import more than one other.
Merge two modules into one.
Route everything through a single function.
Max 5 lines per function.
#
# --- Representation: change the form, not just the behavior ---
Replace a conditional with data: make it table-driven.
Remove a special case by promoting it to the general rule.
Make one function pure: same input, same output, no side effects.
#
# --- Interface & observability ---
Add no behavior you can't demonstrate in one command.
Surface every state change. Nothing the program does stays invisible.
Add a capability that operates on the codebase itself.
Use this session's change inside the project before you finish.
#
# --- Craft & taste ---
Every public name must be a verb phrase under 12 characters.
Ban "manager", "helper", "util", "data", and "handler" from every name.
Make one error message read like genuinely helpful advice.
Of two correct implementations, ship the more beautiful.
Every line the program prints must be sayable aloud without wincing.
#
# --- Inversion: take the harder road on purpose ---
Do the opposite of the obvious approach, and make it work.
Tackle the problem you have been avoiding.
Discard your first solution; ship the second.
#
# --- Proof & delight ---
Make one operation measurably faster and show the numbers.
Hide one easter egg a careful reader would find and smile at.
Keep the README runnable: every command in it must still work.
Leave the next session exactly one TODO, no more.

# Archive Index

One line per published article, so an assistant with no access to the archive itself can
still check a new topic against everything already published. Paste this file when a step
asks for the archive index.

## Usage

| Concern | Step |
|---|---|
| **Read** | Production Step 1b (Archive Scan) and discovery Step 2 (Archive Gap), on a host that cannot search the archive directly. |
| **Write** | Operator maintained. Add a line after each article is published. |

**Write discipline: append.** Add one line per published article, newest last. Correct a line in place if a title changes; never delete one.

If `state/published-index.md` is kept current, this file can be produced from it: same articles, one line each.

| Title | Published | Link | Archive document |
|---|---|---|---|

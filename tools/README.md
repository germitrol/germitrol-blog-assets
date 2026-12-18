# Blog tools

`add_rankmath_toc.py in.html out.html` adds anchors to every heading block and inserts a
Rank Math Table of Contents block after the intro paragraph. The block format was copied from
one Rank Math's editor saved on post 856 (Dec 2026), so it matches what the editor expects.

Workflow notes:
- Feature images go in `feature-images/`; upload via the site's upload-image ability using the raw GitHub URL (repo must stay public).
- If the user has the post open in the editor, ask them to reload before saving, or their save overwrites edits made through the API.

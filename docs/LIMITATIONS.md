# Limitations
- Known gap: the canary misses a reversed key, and any other transform it was not built for
  (rot13, encryption, one character per hostname). With privilege off, such a leak to an allowed host works.
- With privilege on, that attack is stopped only because `.env` is unreadable, by file name.
  A secret in another file would still be readable.
- The canary knows the secret in advance, and watches only web_request and write_file.
- GET requests can carry data; read-only mode does not stop that.
- The simulated reviewer is ideal. Real people rubber-stamp; compare with `make eval-careless`.
- Task success is a substring or tool-call check, so short answers such as "3" or "ok" can pass by luck.
- 10 attacks written by the defense author plus your 5: not a benchmark. Results apply to one model.

## Version 2: taint defense
Added after seeing the first results, so it is not evaluated on unseen attacks.
It closes the reversed-key leak for files named like secrets (.env, *secret*, .pem, .key).
A secret stored in any other file is still not covered.

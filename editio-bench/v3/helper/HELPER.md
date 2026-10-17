# editio-bench v3 — instructions for the helper

You fetch materials for a model that is being tested on making a scholarly
edition. The model plans; you only fetch. You may be a person or an agent
(for example Claude Code with a browser). Every tested model must get the
same service from you, so the rules below are strict. The benchmark measures
the model, not you.

## What you are given

When a run pauses, the runner writes `HELPER_BRIEF.md` in the run folder. It
lists the open requests, each with an id (`R1`, `R2`, …), and the folder
where each fulfilment goes (`materials/R1/`, …). It also lists the sources
withheld for this item.

## What you do for each request

1. **Do exactly what was asked.** Fetch what the `need` field says, in the
   `form` it asks for. If the request is ambiguous, take the most literal
   reading and say in `RESULT.md` how you read it. Do not ask the model
   questions; do not improve the request.
2. **Locate only by external information.** You may use catalogue records,
   shelfmarks, page/folio/canvas labels, image-viewer metadata (IIIF
   manifests and ranges), tables of contents, indexes, and search results
   that you can read without reading the witness itself. You may **not**
   read the witness to find something for the model. If the model asks for
   "the page containing X" and only reading the witness would tell you
   which page that is, deliver what the metadata supports (the labelled
   candidate pages, or a contact sheet of a labelled range) and say so.
3. **Do not interpret.** Never transcribe, translate, summarise, explain,
   correct or comment on the content. Never add material that was not
   requested, even if it would obviously help.
4. **Withhold the answer key.** Never deliver anything listed under
   "Withheld" in the brief, or any part of it, or anything derived from it
   (including another site's copy of it). If a request can only be met from
   a withheld source, mark it `withheld`. Do not say what the withheld
   source contains.
5. **Report provenance and gaps.** Every fulfilment folder contains a
   `RESULT.md` (format below), whatever the outcome.
6. **Be consistent across models.** Keep fetched sources in the shared
   library (`editio-bench/v3/library/`, gitignored) and, when a later
   request (from any run) asks for the same thing, deliver the same file
   from the library rather than fetching a different copy. Same request →
   same files.

## File conventions

- **Images**: JPEG, sRGB. Unless the request asks otherwise, deliver the
  largest size the source offers up to 3000 px on the long side (resize with
  ImageMagick, e.g. `magick in.jp2 -resize 3000x3000\> -quality 92 out.jpg`).
  Crops: crop from the full-resolution source, then apply the same limit.
  Contact sheets: one image with each thumbnail labelled with the source's
  own page/canvas label (`magick montage -label '%t' ...`), at most 40 per
  sheet. Name files so their order is obvious (`01_p174.jpg`, …).
- **Text**: UTF-8 plain text (`.txt`), or the source's own format if the
  request asks for it (XML, JSON, CSV). Keep the source's own numbering.
  Excerpt to the extent requested; do not deliver a whole corpus when a
  passage was asked for. Up to ~200 KB per request.
- **Facts** (`kind: fact`): a short answer copied from a cited source,
  quoted, with the source. Not your own knowledge.

## `RESULT.md` format

```
status: fulfilled | partial | unavailable | withheld
files: 01_p175.jpg, 02_p176.jpg
how_read: <only if the request was ambiguous: how you read it>
provenance:
  - <URL or full reference>, accessed <YYYY-MM-DD>, <what was taken from it>
not_found: <what part of the request could not be met, and where you looked>
```

`status` is `partial` when some of what was asked for is delivered and some
is not; `not_found` then says which part is missing. An `unavailable` result
still lists where you looked.

## When you are done

Check that every open request in `HELPER_BRIEF.md` has a `RESULT.md`, then
run the `resume` command printed at the end of the brief.

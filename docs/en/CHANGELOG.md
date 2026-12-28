# CHANGELOG

## v1.0.0
- Initial release.
- Native GUI (PySide6, Windows / macOS) to rename photos and videos by date.
- Two date sources (file modified date / EXIF taken date). In EXIF mode, files without a date are skipped.
- Video time source selectable ("local time of shooting" / "UTC") for MOV/MP4; videos without a local-time record show "check time" in the list.
- "Check EXIF setup" button to verify exiftool availability (OK/NG), with install guidance when missing.
- Four naming presets plus a custom (strftime) pattern.
- Preview, recursive processing, `-1` numbering on collisions, and undo of renames.
- exiftool is not bundled (install guidance is shown when it is missing).
- Languages (Japanese / English) plus external JSON language packs.
- Docs: README note on Windows 11 Smart App Control blocking the app (turn it off / run from source).

This repository contains an analysis of edited webVTT files created with
Whisper compared to ones from some other vendors.

The VTT files were obtained from.

https://drive.google.com/drive/folders/1JXy5f4pONH-WWUPw-DF94GCovdFUAeYm

and placed in in the "data" directory as is.

To process:

```
uv run python process.py
```

The output is written to the "docs" folder.

The diffs are created with https://github.com/edsu/vttdiff

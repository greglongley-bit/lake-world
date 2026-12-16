# The position record

`world_history.bin` is the second-by-second record of where every resident and object was during the run (about 379 MB). GitHub does not accept single files over 100 MB, so it is stored here in five pieces.

To rebuild the original file, put the pieces back together in order.

On Linux or macOS:

    cat world_history.bin.part0* > world_history.bin

On Windows (Command Prompt):

    copy /b world_history.bin.part00+world_history.bin.part01+world_history.bin.part02+world_history.bin.part03+world_history.bin.part04 world_history.bin

`SHA256SUMS.txt` holds the checksums of the original files, so you can confirm the rebuilt file is identical.

`tracks.pkl.gz` is the set of positions extracted from the record by `analysis/extract_tracks.py`, compressed with gzip. Unzip it to get `tracks.pkl`, which the analysis scripts read.

## Format of world_history.bin

A sequence of frames. Each frame is a 4-byte big-endian length followed by that many bytes of zlib-compressed JSON. `analysis/extract_tracks.py` and `analysis/extract_objects.py` show how to read it.

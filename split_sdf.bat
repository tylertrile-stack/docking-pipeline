@echo off
REM Split every .sdf in this folder into one file per molecule.
REM Requires Open Babel on PATH.
REM
REM Usage: run inside the folder holding the .sdf files.

if not exist split_sdf mkdir split_sdf

for %%f in (*.sdf) do (
    echo Splitting %%f ...
    obabel "%%f" -O "split_sdf\%%~nf_#.sdf" -m
)

echo Done. Check split_sdf\
pause

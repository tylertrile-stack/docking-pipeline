@echo off
REM Copy the PDBQT files named in a shortlist out of a larger library.
REM
REM The shortlist is a text file with a header row, one entry per line, where
REM the identifier is the text before the first colon, and before the first
REM underscore within that. Adjust the delimiters below if your list differs.
REM
REM Usage: edit the three paths, then run.

set "SOURCE=.\pdbqt_library"
set "LIST=.\selected_names.txt"
set "DEST=.\selected_pdbqt"

mkdir "%DEST%" 2>nul

for /f "usebackq skip=1 tokens=1 delims=:" %%A in ("%LIST%") do (
    for /f "tokens=1 delims=_" %%B in ("%%A") do (
        if exist "%SOURCE%\%%B.pdbqt" (
            copy "%SOURCE%\%%B.pdbqt" "%DEST%\" >nul
        ) else (
            echo Missing: %%B.pdbqt
        )
    )
)

echo Done.
pause

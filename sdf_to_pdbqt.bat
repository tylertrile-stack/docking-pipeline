@echo off
REM Convert every .sdf in this folder to .pdbqt for AutoDock Vina.
REM Requires Open Babel on PATH.
REM
REM NOTE: --gen3d and --minimize generate and relax coordinates, so the output
REM geometry is NOT the input geometry. Keep original docked poses elsewhere
REM if you need them for pose analysis.

if not exist pdbqt_out mkdir pdbqt_out

for %%f in (*.sdf) do (
    echo Converting %%f ...
    obabel "%%f" -O "pdbqt_out\%%~nf.pdbqt" -h --gen3d --minimize --ff MMFF94 --partialcharge gasteiger
)

echo Done. Check pdbqt_out\ and inspect a few files before docking.
pause

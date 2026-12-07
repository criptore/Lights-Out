# Oral deck

`lights-out-deck.pptx` / `.pdf` (20 slides) follow the four parts of the oral:
1. Problem, data and night light (Erik): slides 3 to 6
2. Method and test protocol (Thierry): slides 7 to 9
3. Classifier results and Hurricane Ida (Thomas): slides 10 to 15
4. Restoration time and conclusion (Josh): slides 16 to 20

Speaker notes are in the PPTX. All numbers come from `results/` and the report.

To rebuild (needs `python-pptx`, `matplotlib`, `pandas` and LibreOffice for the PDF), from the repository root:

```
python presentation/src/charts.py . presentation/src/assets
python presentation/src/build_deck.py . presentation/src/assets presentation/lights-out-deck.pptx
soffice --headless --convert-to pdf --outdir presentation presentation/lights-out-deck.pptx
```

# Build notes

`main.tex` is the authoritative ACM `acmart`/`sigconf` manuscript source. The final PDF is compiled from that source with the open-source Tectonic 0.17.0 executable. The prior MiKTeX failure remains a local toolchain note only; the final manuscript does not use ReportLab.

Reproduction command:

```powershell
cd paper/ssdbm2027
..\..\tools\tectonic-0.17.0\tectonic.exe --keep-logs --keep-intermediates main.tex
```

The current final `main.pdf` is 11 pages on letter paper, including references, within the SSDBM 12-page limit. It was rasterized at 200 dpi in `final_render_scientifically_ready2_200/` and every page was inspected, including enlarged views of pages 1, 4, 6, 9, and 11. The compiler emits ordinary underfull/overfull diagnostics in dense pages; the final visual pass found no clipped figure, overlapping labels, broken references, or unreadable required figure text. These diagnostics remain recorded in the build log and are not treated as scientific evidence.

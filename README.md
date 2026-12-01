# Mahad Ali Khan · Architecture portfolio

Open `index.html` in a browser, or run this command from this folder and visit [the local preview](http://127.0.0.1:4187/).

```sh
python3 -m http.server 4187 --bind 127.0.0.1
```

The published pages use static HTML, CSS, and JavaScript. The responsive images, font, and one-page CV are included locally. Serve this portfolio directory to keep the original project files and private source CV outside the website.

## Editing

Update project descriptions, gallery order, or CV entries in `source/content.py`. Run `python3 -B source/build.py` to regenerate the HTML. The media inventory in `source/media.json` maps each image to its original file and sheet number. Image variants live in `assets/media/`.

To regenerate the PDF after a CV change, use Python with ReportLab 4 installed and run `python3 -B source/build_cv.py`. The PDF and web profile read the same contact, education, and experience records.

To rebuild the 20-page architecture portfolio, run `python3 -B source/build_portfolio.py` from this directory with ReportLab 4, PyMuPDF 1.26.5, Pillow, fontTools and Brotli installed. Keep the original project folders alongside this directory so the builder can embed the original vector drawings and museum board. The downloadable edition is saved in `assets/Mahad-Ali-Khan-Architecture-Portfolio.pdf`.

#!/usr/bin/env python3
"""
Εξάγει το λογότυπο από το πρωτότυπο αρχείο του γραφίστα.

  python3 brand/build-logo.py

Πηγές (brand/source/):
  vs-logo.ai         το λογότυπο (πρωτότυπο: tshirt_stamp.ai)
                       σελίδα 1 = κάθετη διάταξη, σελίδα 2 = οριζόντια
  piston-emblem.ai   η γροθιά με το πιστόνι (πρωτότυπο: pattern logo.ai)

Τα .ai του Illustrator είναι PDF από μέσα, οπότε το PyMuPDF διαβάζει τις
διαδρομές όπως ακριβώς τις σχεδίασε ο γραφίστας. Δεν γίνεται tracing:
κάθε καμπύλη είναι η αυθεντική, απλώς ξαναγράφεται σε καθαρό SVG με
τα χρώματα του κάθε variant.

Πώς είναι φτιαγμένο το σήμα: το μπλε παραλληλόγραμμο έχει το V ως τρύπα,
και τα δύο λευκά κομμάτια αφήνουν ανάμεσά τους το S. Δηλαδή το V και το S
είναι διάφανα και παίρνουν το χρώμα του φόντου, γι' αυτό σε ανοιχτό φόντο
τα λευκά κομμάτια γίνονται ink.

Παράγει στο public/brand/:
  logo.svg / logo-dark.svg / logo-mono.svg     οριζόντιο (ανοιχτό / σκούρο / μονόχρωμο)
  logo-stacked.svg / logo-stacked-dark.svg     κάθετο
  mark.svg / mark-dark.svg                     μόνο το VS
  favicon.svg                                  VS σε σκούρο τετράγωνο
  emblem.svg                                   γροθιά-πιστόνι, μονόχρωμο κρεμ
  logo.png / logo-dark.png / mark.png          PNG exports

Μετά: python3 brand/build-icons.py (favicons) και
      python3 brand/build-media.py --og (og-image) — ή όλα μαζί: npm run brand

Απαιτεί: pymupdf, pillow
"""
import os

import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "brand", "source")
OUT = os.path.join(ROOT, "public", "brand")

# Το μπλε του αρχείου είναι CMYK 87/75/0/0. Αυτό είναι το sRGB που βγάζει
# το ICC profile του ίδιου του αρχείου, δηλαδή ό,τι έβλεπε ο γραφίστας.
BLUE = "#3C55A6"
INK = "#16181D"
# Το κρεμ του emblem (CMYK 15/13/21/0 στο αρχείο).
CREAM = "#D7D2C4"
WHITE = "#FFFFFF"

TITLE = "VS Motorvation"


def fmt(v, prec=3):
    s = f"{v:.{prec}f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def path_d(drawing, ox, oy, prec=3):
    """Τα items του get_drawings σε SVG path data, μετατοπισμένα κατά (ox, oy)."""
    out, cur = [], None
    f = lambda v: fmt(v, prec)

    def pt(p):
        return f"{f(p.x - ox)} {f(p.y - oy)}"

    for item in drawing["items"]:
        op = item[0]
        if op == "re":
            r = item[1]
            out.append(f"M{f(r.x0 - ox)} {f(r.y0 - oy)}h{f(r.width)}"
                       f"v{f(r.height)}h{f(-r.width)}Z")
            cur = None
            continue
        if op == "qu":
            q = item[1]
            out.append(f"M{pt(q.ul)}L{pt(q.ur)}L{pt(q.lr)}L{pt(q.ll)}Z")
            cur = None
            continue
        start = item[1]
        if cur is None or abs(start.x - cur.x) > 1e-3 or abs(start.y - cur.y) > 1e-3:
            if cur is not None:
                out.append("Z")
            out.append(f"M{pt(start)}")
        if op == "l":
            out.append(f"L{pt(item[2])}")
            cur = item[2]
        elif op == "c":
            out.append(f"C{pt(item[2])} {pt(item[3])} {pt(item[4])}")
            cur = item[4]
    if cur is not None:
        out.append("Z")
    return "".join(out)


def is_blue(d):
    r, g, b = d["fill"]
    return b > 0.5 and r < 0.4


def load_logo(page_no):
    """Χωρίζει τις διαδρομές μιας σελίδας του vs-logo.ai σε ρόλους."""
    page = pymupdf.open(os.path.join(SRC, "vs-logo.ai"))[page_no]
    # Η πρώτη διαδρομή είναι το μαύρο φόντο της σελίδας.
    shapes = [d for d in page.get_drawings() if d["rect"].width < page.rect.width * 0.9]
    mark_blue = [d for d in shapes if is_blue(d) and d["rect"].height > 100]
    mark_rect = pymupdf.Rect(mark_blue[0]["rect"])
    mark_white = [d for d in shapes if not is_blue(d) and d["rect"].height > 100]
    for d in mark_white:
        mark_rect |= d["rect"]
    word_top = [d for d in shapes if not is_blue(d) and d["rect"].height < 100]
    word_bottom = [d for d in shapes if is_blue(d) and d["rect"].height < 100]
    full = pymupdf.Rect(mark_rect)
    for d in word_top + word_bottom:
        full |= d["rect"]
    return {
        "mark_blue": mark_blue, "mark_white": mark_white,
        "word_top": word_top, "word_bottom": word_bottom,
        "mark_rect": mark_rect, "full_rect": full,
    }


def svg_doc(rect, layers, pad=2.0, background=None, square=False):
    """layers: [(fill, [drawings])]. Το viewBox ξεκινά στο 0 0."""
    x0, y0 = rect.x0 - pad, rect.y0 - pad
    w, h = rect.width + 2 * pad, rect.height + 2 * pad
    body = []
    if square:
        side = max(w, h)
        x0 -= (side - w) / 2
        y0 -= (side - h) / 2
        w = h = side
    if background:
        body.append(f'  <rect width="{fmt(w)}" height="{fmt(h)}" fill="{background}"/>')
    for fill, drawings in layers:
        d = "".join(path_d(dr, x0, y0) for dr in drawings)
        body.append(f'  <path fill="{fill}" d="{d}"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(w)} {fmt(h)}" '
        f'width="{fmt(w)}" height="{fmt(h)}" role="img" aria-label="{TITLE}">\n'
        f"  <title>{TITLE}</title>\n" + "\n".join(body) + "\n</svg>\n"
    )


def variants(logo, fg, blue=BLUE):
    return [
        (blue, logo["mark_blue"]),
        (fg, logo["mark_white"]),
        (fg, logo["word_top"]),
        (blue, logo["word_bottom"]),
    ]


def emblem_svg():
    """
    Η γροθιά με το πιστόνι, ως μονόχρωμο σχέδιο με πραγματική διαφάνεια.

    Στο αρχείο είναι κρεμ σχήματα με σκούρες λεπτομέρειες ζωγραφισμένες
    από πάνω (σκιές, πτυχώσεις, φθορά). Τα κάνουμε mask: κρεμ = ορατό,
    σκούρο = τρύπα, με τη σειρά που τα ζωγράφισε ο γραφίστας. Έτσι το
    σχέδιο κάθεται πάνω σε οποιοδήποτε φόντο. Το χρώμα είναι ψημένο μέσα
    (όχι currentColor), γιατί μπαίνει με <img>.

    Οι συντεταγμένες είναι σε artboard 8000px, οπότε ένα δεκαδικό αρκεί
    και το αρχείο πέφτει στο μισό.
    """
    page = pymupdf.open(os.path.join(SRC, "piston-emblem.ai"))[0]
    shapes = [d for d in page.get_drawings() if d["rect"].width < page.rect.width * 0.9]
    rect = pymupdf.Rect(shapes[0]["rect"])
    for d in shapes:
        rect |= d["rect"]
    pad = 4
    x0, y0 = rect.x0 - pad, rect.y0 - pad
    w, h = rect.width + 2 * pad, rect.height + 2 * pad

    def light(d):
        return sum(d["fill"]) / 3 > 0.5

    # Συνεχόμενα σχήματα ίδιου τόνου σε ένα <path>, για μικρότερο αρχείο.
    runs = []
    for d in shapes:
        tone = "#fff" if light(d) else "#000"
        if runs and runs[-1][0] == tone:
            runs[-1][1].append(d)
        else:
            runs.append((tone, [d]))
    paths = "\n".join(
        f'      <path fill="{tone}" d="{"".join(path_d(d, x0, y0, 1) for d in ds)}"/>'
        for tone, ds in runs
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(w)} {fmt(h)}" '
        f'width="{fmt(w)}" height="{fmt(h)}" aria-hidden="true">\n'
        f'  <mask id="emblem" maskUnits="userSpaceOnUse" x="0" y="0" '
        f'width="{fmt(w)}" height="{fmt(h)}">\n'
        f"{paths}\n  </mask>\n"
        f'  <rect width="{fmt(w)}" height="{fmt(h)}" fill="{CREAM}" mask="url(#emblem)"/>\n'
        f"</svg>\n"
    )


def png(svg_path, png_path, width):
    doc = pymupdf.open(svg_path)
    page = doc[0]
    zoom = width / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=True)
    pix.save(png_path)
    print(f"  wrote {png_path} ({pix.width}x{pix.height})")


def write(name, text):
    path = os.path.join(OUT, name)
    with open(path, "w") as f:
        f.write(text)
    print(f"  wrote {path} ({len(text) // 1024} KB)")
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    horizontal = load_logo(1)
    stacked = load_logo(0)

    write("logo.svg", svg_doc(horizontal["full_rect"], variants(horizontal, INK)))
    write("logo-dark.svg", svg_doc(horizontal["full_rect"], variants(horizontal, WHITE)))
    write("logo-mono.svg", svg_doc(
        horizontal["full_rect"], variants(horizontal, "currentColor", "currentColor")))
    write("logo-stacked.svg", svg_doc(stacked["full_rect"], variants(stacked, INK)))
    write("logo-stacked-dark.svg", svg_doc(stacked["full_rect"], variants(stacked, WHITE)))

    mark = lambda fg: [(BLUE, horizontal["mark_blue"]), (fg, horizontal["mark_white"])]
    write("mark.svg", svg_doc(horizontal["mark_rect"], mark(INK)))
    write("mark-dark.svg", svg_doc(horizontal["mark_rect"], mark(WHITE)))
    # Στο favicon το σήμα κάθεται σε σκούρο τετράγωνο: τα διάφανα V και S
    # χρειάζονται φόντο, αλλιώς σε ανοιχτό tab bar χάνονται.
    write("favicon.svg", svg_doc(horizontal["mark_rect"], mark(WHITE), pad=22,
                                 background="#0A0C10", square=True))
    write("emblem.svg", emblem_svg())

    png(os.path.join(OUT, "logo.svg"), os.path.join(OUT, "logo.png"), 2000)
    png(os.path.join(OUT, "logo-dark.svg"), os.path.join(OUT, "logo-dark.png"), 2000)
    png(os.path.join(OUT, "mark.svg"), os.path.join(OUT, "mark.png"), 800)


if __name__ == "__main__":
    main()

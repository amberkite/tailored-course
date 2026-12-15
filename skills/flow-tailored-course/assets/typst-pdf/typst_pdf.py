#!/usr/bin/env python3
"""typst_pdf : fondation de production de PDF par Typst (moteur générique, sans identité visuelle).

Ce que fait ce module, pour n'importe quel builder :
- compiler un document Typst en PDF, hors ligne : paquets Typst lus depuis un dossier épinglé
  (jamais packages.typst.org), polices lues depuis les dossiers donnés, polices système ignorées ;
  PDF/UA-1 par défaut (Typst refuse ce qui casse la norme pendant l'écriture) ;
- interroger le document (`query`) pour relire des métadonnées posées par le gabarit ;
- préparer les formules LaTeX pour mitex (le lecteur LaTeX de Typst) : relever les formules mal
  formées que mitex accepterait en silence, réécrire ce que mitex ne lit pas, lister les macros
  qu'il ne connaît pas.

Ce qu'il ne fait pas : la mise en page, les couleurs, les polices. Elles viennent du gabarit Typst
et des polices d'une skill style-* (comme pour fmt-pdf-print).

Bibliothèque standard + le paquet Python `typst` (épinglé : TYPST_PY). Sans réseau.

    python3 typst_pdf.py --autotest     contrôle le module (compile un PDF de test)
    python3 typst_pdf.py --check        vérifie les paquets Typst épinglés et leurs licences
"""
import hashlib
import json
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PACKAGES_DIR = HERE / "typst-packages"
# Épinglés : le compilateur 0.14.2 est celui de typst.ts 0.7.0 (le moteur d'un artefact claude.ai).
TYPST_PY = "0.14.9"
TYPST_VERSION = "0.14.2"
PACKAGES = {"cmarker": "0.1.8", "mitex": "0.2.8", "droplet": "0.3.1"}
MITEX_BUILTIN = {"left", "right", "begin", "end"}  # lus par mitex lui-même, absents de sa spec
TYPST_FONTS = ("NewCMMath", "DejaVuSansMono")  # embarquées dans Typst : formules, code
FORMULA = re.compile(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$", re.S)

# LaTeX que KaTeX lit et que mitex 0.2.8 ne lit pas, réécrit en un équivalent que mitex lit :
# \overparen{AB} (un arc, géométrie) et alignat (aligned avec un nombre de colonnes).
REWRITES = (
    (re.compile(r"\\overparen\b"), r"\\overset{\\frown}"),
    (re.compile(r"\\begin\{alignat\*?\}\{\d+\}"), r"\\begin{aligned}"),
    (re.compile(r"\\end\{alignat\*?\}"), r"\\end{aligned}"),
)


class TypstPdfError(Exception):
    """Le paquet `typst` manque, ou un paquet Typst épinglé est absent."""


def compiler():
    """Le module `typst` (paquet Python), ou TypstPdfError."""
    try:
        import typst
    except ImportError:
        raise TypstPdfError(f"le paquet Python `typst` manque : pip install typst=={TYPST_PY}") from None
    return typst


def mitex_spec(package_path=PACKAGES_DIR):
    return pathlib.Path(package_path) / "preview" / "mitex" / PACKAGES["mitex"] / "specs" / "latex" / "standard.typ"


def preamble():
    """Les imports Typst des paquets épinglés (à mettre en tête du document), et `mx` : une formule
    LaTeX lue par mitex, avec sa source comme texte alternatif (PDF/UA-1 l'exige)."""
    return ('#import "@preview/cmarker:{cmarker}"\n#import "@preview/mitex:{mitex}": mitex\n'
            '#import "@preview/droplet:{droplet}": dropcap\n'
            '#let mx(block: false, src) = {{ set math.equation(alt: src); mitex(src, block: block) }}\n'
            .format(**PACKAGES))


def latex_problems(text):
    """Les formules que KaTeX refuserait et que mitex accepte en silence : accolades déséquilibrées,
    \\left sans \\right, \\begin sans son \\end. Un builder s'arrête dessus."""
    bad = []
    for m in FORMULA.finditer(text):
        f = m.group(1) or m.group(2)
        g = re.sub(r"\\[{}]", "", f)
        depth = 0
        for c in g:
            depth += (c == "{") - (c == "}")
            if depth < 0:
                break
        stack, env_ok = [], True
        for kind, name in re.findall(r"\\(begin|end)\{([^}]*)\}", f):
            if kind == "begin":
                stack.append(name)
            elif not stack or stack.pop() != name:
                env_ok = False
        if depth != 0 or len(re.findall(r"\\left\b", f)) != len(re.findall(r"\\right\b", f)) \
                or stack or not env_ok:
            bad.append(f.strip())
    return bad


def mitex_commands(package_path=PACKAGES_DIR):
    """Les commandes et environnements LaTeX que mitex connaît : les clés de sa spec standard."""
    text = mitex_spec(package_path).read_text(encoding="utf-8")
    body = text[text.index(") = process-spec(("):text.index("// export:")]
    return set(re.findall(r'(?m)^  "?([A-Za-z@][A-Za-z@*]*)"?\s*:', body)) | MITEX_BUILTIN


def rewrite_latex(text):
    """Le texte, formules que mitex ne sait pas lire réécrites (REWRITES) ; le reste inchangé."""
    def one(m):
        f = m.group(0)
        for rx, to in REWRITES:
            f = rx.sub(to, f)
        return f
    return FORMULA.sub(one, text)


def unknown_macros(text, known=None):
    """Les commandes ou environnements LaTeX des formules que mitex ne connaît pas (triés)."""
    known = known or mitex_commands()
    out = set()
    for m in FORMULA.finditer(text):
        f = m.group(1) or m.group(2)
        out |= {"\\" + c for c in re.findall(r"\\([A-Za-z]+)", f) if c not in known}
        out |= {"{" + e + "}" for e in re.findall(r"\\begin\{([^}]*)\}", f) if e not in known}
    return sorted(out)


def options(root, font_paths=(), package_path=PACKAGES_DIR):
    """Les arguments communs de compile et query : racine, polices données seulement, paquets épinglés."""
    return dict(root=str(root), font_paths=[str(p) for p in font_paths], ignore_system_fonts=True,
                package_path=str(package_path))


def compile_pdf(doc, pdf_path, root, font_paths=(), package_path=PACKAGES_DIR, standards=("ua-1",)):
    """Compile `doc` (texte Typst) en PDF. Renvoie '' ou le message d'erreur de Typst (avec ses conseils)."""
    typst = compiler()
    try:
        typst.compile(doc.encode("utf-8"), output=str(pdf_path), pdf_standards=list(standards),
                      **options(root, font_paths, package_path))
    except typst.TypstError as e:
        hints = "; ".join(getattr(e, "hints", []) or [])
        return f"FAILED: {e}" + (f" ({hints})" if hints else "")
    return ""


def query(doc, label, root, font_paths=(), package_path=PACKAGES_DIR, one=False):
    """La valeur des `#metadata(...) <label>` du document, décodée du JSON."""
    typst = compiler()
    return json.loads(typst.query(doc.encode("utf-8"), label, field="value", one=one,
                                  **options(root, font_paths, package_path)))


def check(package_path=PACKAGES_DIR):
    """Les problèmes des paquets épinglés : dossier ou licence absents (liste vide si tout va bien)."""
    bad = []
    for name, version in PACKAGES.items():
        d = pathlib.Path(package_path) / "preview" / name / version
        if not (d / "typst.toml").is_file() or not any(d.glob("LICENSE*")):
            bad.append(f"paquet {name} {version} ou sa licence absent de {package_path}")
    return bad


def autotest():
    bad = check()
    ok = lambda cond, msg: cond or bad.append(msg)  # noqa: E731
    ok(rewrite_latex(r"$\overparen{AB}$") == r"$\overset{\frown}{AB}$", "réécriture overparen")
    ok(rewrite_latex(r"$$\begin{alignat}{2}x&=1\end{alignat}$$") == r"$$\begin{aligned}x&=1\end{aligned}$$",
       "réécriture alignat")
    ok(rewrite_latex(r"\overparen hors formule") == r"\overparen hors formule", "texte hors formule touché")
    ok(latex_problems(r"$\frac{1}{2$ et $\left( x$") == [r"\frac{1}{2", r"\left( x"], "formules mal formées")
    ok(unknown_macros(r"$\frac{1}{2} \nimportequoi$") == [r"\nimportequoi"], "macro inconnue")
    ok(unknown_macros(rewrite_latex(r"$\overparen{AB}$ $$\begin{alignat}{2}x\end{alignat}$$")) == [],
       "les réécritures laissent une macro inconnue")
    try:
        compiler()
    except TypstPdfError as e:
        print(f"{e} : compilation non testée")
    else:
        doc = (preamble() + '#set document(title: "Essai", date: none)\n#set text(lang: "fr")\n'
               "= Essai\nUne formule : #mx(`" + rewrite_latex(r"$\overparen{AB} = \frac{1}{2}$")[1:-1] + "`.text)\n"
               "#metadata((n: 1)) <essai>\n")
        with tempfile.TemporaryDirectory() as tmp:
            pdfs = []
            for k in range(2):
                out = pathlib.Path(tmp) / f"e{k}.pdf"
                err = compile_pdf(doc, out, tmp)
                ok(not err, f"compilation : {err}")
                pdfs.append(out.read_bytes() if out.exists() else b"")
            ok(pdfs[0][:5] == b"%PDF-", "pas de PDF")
            ok(pdfs[0] == pdfs[1], "deux compilations du même document diffèrent")
            ok(query(doc, "<essai>", tmp, one=True) == {"n": 1}, "query")
            ok(compile_pdf("#image(\"absent.png\")", pathlib.Path(tmp) / "x.pdf", tmp).startswith("FAILED"),
               "une erreur Typst n'est pas rendue")
    if bad:
        print("AUTOTEST ÉCHOUÉ :\n  - " + "\n  - ".join(bad))
        return 1
    print("autotest : ok (réécritures, formules, macros, PDF/UA-1 identique deux fois, query)")
    return 0


def sha256(path=__file__):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


if __name__ == "__main__":
    if sys.argv[1:] == ["--autotest"]:
        sys.exit(autotest())
    if sys.argv[1:] == ["--check"]:
        problems = check()
        print("\n".join(problems) or "paquets épinglés : ok")
        sys.exit(1 if problems else 0)
    print(__doc__)
    sys.exit(2)

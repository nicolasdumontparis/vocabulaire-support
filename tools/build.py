#!/usr/bin/env python3
"""Builds the static support and privacy pages of the vocabulary game with Renardo in 13 languages.

    python3 tools/build.py

Writes index.html (language chooser), <lang>/index.html (support) and <lang>/privacy.html
at the root of the repository, served by GitHub Pages. The texts live in content_a.py and
content_b.py; edit them there, then rebuild.
"""
import html
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from content_a import L as A  # noqa: E402
from content_b import L as B  # noqa: E402

BASE = "https://nicolasdumontparis.github.io/vocabulaire-support/"
EMAIL = "nicolas@sent.com"
ORDER = ["en", "fr", "es", "pt", "zh-hans", "hi", "ar", "ru", "de", "ja", "ko", "it", "id"]
LANGS = {**A, **B}
assert sorted(LANGS) == sorted(ORDER), sorted(LANGS)
NB = " "


def fr_typo(text):
    """French spacing: no-break space before : ; ! ? » and after «."""
    text = re.sub(r" ([:;!?»])", NB + r"\1", text)
    return text.replace("« ", "«" + NB)


def localized(code):
    lang = dict(LANGS[code])
    if code == "fr":
        for key, value in list(lang.items()):
            if isinstance(value, str) and key not in ("html", "dir", "native"):
                lang[key] = fr_typo(value)
            elif isinstance(value, list):
                lang[key] = [tuple(fr_typo(x) for x in item) if isinstance(item, tuple) else fr_typo(item) for item in value]
    return lang


e = html.escape


def head(lang, title, description, page, depth):
    up = "../" * depth
    alternates = "\n".join(
        f'  <link rel="alternate" hreflang="{LANGS[c]["html"]}" href="{BASE}{c}/{page}">' for c in ORDER)
    return f"""<!doctype html>
<html lang="{lang['html']}" dir="{lang['dir']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="canonical" href="{BASE}{lang['code']}/{page}">
{alternates}
  <link rel="alternate" hreflang="x-default" href="{BASE}">
  <link rel="icon" href="{up}favicon.png">
  <link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
  <link rel="stylesheet" href="{up}styles.css">
</head>"""


def picker(lang, page):
    items = "\n".join(
        f'          <li><a href="../{c}/{page}" hreflang="{LANGS[c]["html"]}" lang="{LANGS[c]["html"]}"'
        + (' aria-current="true"' if c == lang["code"] else "") + f'>{e(LANGS[c]["native"])}</a></li>'
        for c in ORDER)
    return f"""      <details class="lang">
        <summary><span aria-hidden="true">🌐</span> {e(lang['native'])}<span class="visually-hidden"> · {e(lang['language'])}</span></summary>
        <ul>
{items}
        </ul>
      </details>"""


def header(lang, page):
    return f"""  <header class="top">
    <a class="brand" href="./"><img src="../icon.jpg" alt="" width="44" height="44"><span>{e(lang['name'])}</span></a>
{picker(lang, page)}
  </header>"""


def footer(lang, page):
    current = ' aria-current="page"'
    return f"""  <footer>
    <nav>
      <a href="./"{current if page == "" else ""}>{e(lang['support'])}</a>
      <a href="privacy.html"{current if page == "privacy.html" else ""}>{e(lang['privacy'])}</a>
      <a href="mailto:{EMAIL}">{EMAIL}</a>
    </nav>
    <p>© 2026 Nicolas Dumont</p>
  </footer>"""


def support_page(code):
    lang = localized(code)
    lang["code"] = code
    facts = "\n".join(f"          <li>{e(f)}</li>" for f in lang["facts"])
    faq = "\n".join(
        f"""        <details class="qa"{' open' if i == 0 else ''}>
          <summary>{e(q)}</summary>
          <p>{e(a)}</p>
        </details>""" for i, (q, a) in enumerate(lang["faq"]))
    title = f"{lang['name']} — {lang['support']}"
    return f"""{head(lang, title, lang['about'], '', 1)}
<body>
<div class="shell">
{header(lang, '')}
  <main>
    <section class="hero">
      <img src="../icon.jpg" alt="" width="168" height="168">
      <div>
        <h1>{e(lang['name'])}</h1>
        <p class="lede">{e(lang['tagline'])}</p>
      </div>
    </section>
    <section class="card about" aria-labelledby="about">
      <h2 id="about">{e(lang['about_h'])}</h2>
      <p>{e(lang['about'])}</p>
      <ul class="facts">
{facts}
      </ul>
    </section>
    <section class="faq" aria-labelledby="faq">
      <h2 id="faq">{e(lang['faq_h'])}</h2>
{faq}
    </section>
    <section class="card contact" aria-labelledby="contact">
      <h2 id="contact">{e(lang['contact_h'])}</h2>
      <p>{e(lang['contact'])} <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <p class="tip">{e(lang['contact_tip'])}</p>
    </section>
  </main>
{footer(lang, '')}
</div>
</body>
</html>
"""


def privacy_page(code):
    lang = localized(code)
    lang["code"] = code
    sections = []
    for i, (h, p) in enumerate(lang["sections"]):
        last = i == len(lang["sections"]) - 1
        body = f'{e(p)} <a href="mailto:{EMAIL}">{EMAIL}</a>' if last else e(p)
        sections.append(f"""    <section class="card">
      <h2>{e(h)}</h2>
      <p>{body}</p>
    </section>""")
    title = f"{lang['name']} — {lang['privacy_h']}"
    return f"""{head(lang, title, lang['sections'][0][1], 'privacy.html', 1)}
<body>
<div class="shell">
{header(lang, 'privacy.html')}
  <main class="policy">
    <h1>{e(lang['privacy_h'])}</h1>
    <p class="date">{e(lang['updated'])}</p>
{chr(10).join(sections)}
  </main>
{footer(lang, 'privacy.html')}
</div>
</body>
</html>
"""


ANDROID = {
    "en": ("Vocabulary Games for Kids for Android — Privacy Policy", "Effective date: December 24, 2026", [
        ("In short", "The app collects no data for the developer. There is no account, no advertising, no analytics and no tracker. The only exchange with the network is the purchase, handled by Google Play."),
        ("What stays on the device", "Settings and progress (words met, how well each word is remembered, days and minutes of play) are saved only on the device, to make the game work. The app sends them nowhere. If you turned on Android backup, they are part of your own Google backup. You can erase the progress of a language in the parents’ area, or all of it by uninstalling the app or clearing its data."),
        ("Free week", "To count the 7 free days, the date of the first opening, the date of the last use and whether the purchase was made are kept on the device. They say nothing about the child."),
        ("Purchases", "The single in-app purchase is handled entirely by Google Play. The developer receives no payment details. The app asks Google Play whether the purchase was made, in order to open the game; Google processes your purchase history under its own privacy policy. This exchange is encrypted."),
        ("Permissions", "The app does not use the camera, the microphone, the location, the contacts or the photos, and does not use the advertising ID. The only permissions are those of the Google Play purchase library."),
        ("Children", "The app is designed for children aged 6 to 8. It has no advertising, no link to the outside and no way to communicate with other people. The purchase and the parents’ area are behind a question for grown-ups. The voices are files included in the app, made by artificial intelligence while the app was being built; nothing is sent to an artificial intelligence while your child plays."),
        ("Contact", "Publisher: Nicolas Dumont, independent developer (France). For any question about this policy, write to"),
    ]),
    "fr": ("Vocabulaire anglais enfant pour Android — Politique de confidentialité", "Date d’effet : 24 décembre 2026", [
        ("En bref", "L’app ne collecte aucune donnée pour le développeur. Il n’y a ni compte, ni publicité, ni mesure d’audience, ni traceur. Le seul échange avec le réseau est l’achat, traité par Google Play."),
        ("Ce qui reste sur l’appareil", "Les réglages et la progression (mots rencontrés, mémoire de chaque mot, jours et minutes de jeu) sont enregistrés uniquement sur l’appareil, pour faire fonctionner le jeu. L’app ne les envoie nulle part. Si vous avez activé la sauvegarde Android, ils font partie de votre propre sauvegarde Google. Vous pouvez effacer la progression d’une langue dans l’espace parents, ou tout effacer en désinstallant l’app ou en supprimant ses données."),
        ("Semaine gratuite", "Pour compter les 7 jours gratuits, la date de la première ouverture, celle de la dernière utilisation et l’indication que l’achat a été fait sont gardées sur l’appareil. Elles ne disent rien de l’enfant."),
        ("Achats", "L’achat unique est entièrement traité par Google Play. Le développeur ne reçoit aucune information de paiement. L’app demande à Google Play si l’achat a été fait, pour ouvrir le jeu ; Google traite votre historique d’achats selon sa propre politique de confidentialité. Cet échange est chiffré."),
        ("Autorisations", "L’app n’utilise ni la caméra, ni le micro, ni la localisation, ni les contacts, ni les photos, ni l’identifiant publicitaire. Les seules autorisations sont celles de la bibliothèque d’achat de Google Play."),
        ("Enfants", "L’app est conçue pour les enfants de 6 à 8 ans. Elle ne contient ni publicité, ni lien vers l’extérieur, ni moyen de communiquer avec d’autres personnes. L’achat et l’espace parents sont derrière une question pour adultes. Les voix sont des fichiers inclus dans l’app, créés par une intelligence artificielle pendant sa fabrication ; rien n’est envoyé à une intelligence artificielle pendant que votre enfant joue."),
        ("Contact", "Éditeur : Nicolas Dumont, développeur indépendant (France). Pour toute question sur cette politique, écrivez à"),
    ]),
}


def android_page():
    """The policy of the Android app, in English and French on one page (the address given to Google Play)."""
    blocks = []
    for code, (title, date, sections) in ANDROID.items():
        typo = fr_typo if code == "fr" else (lambda x: x)
        cards = "\n".join(f'    <section class="card">\n      <h2>{e(typo(h))}</h2>\n      <p>{e(typo(p))}' + (f' <a href="mailto:{EMAIL}">{EMAIL}</a>' if h == "Contact" else "") + "</p>\n    </section>" for h, p in sections)
        blocks.append(f'  <main class="policy" lang="{code}" id="{code}">\n    <h1>{e(typo(title))}</h1>\n    <p class="date">{e(typo(date))}</p>\n{cards}\n  </main>')
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>{e(ANDROID['en'][0])}</title>
  <link rel="canonical" href="{BASE}android/">
  <link rel="icon" href="../favicon.png">
  <link rel="stylesheet" href="../styles.css">
</head>
<body>
<div class="shell">
  <p><a href="#fr">Français</a></p>
{chr(10).join(blocks)}
  <footer><p>© 2026 Nicolas Dumont</p></footer>
</div>
</body>
</html>
"""


def chooser():
    cards = "\n".join(
        f'      <li><a href="{c}/" hreflang="{LANGS[c]["html"]}" lang="{LANGS[c]["html"]}" dir="{LANGS[c]["dir"]}">'
        f'<strong>{e(LANGS[c]["native"])}</strong><span>{e(LANGS[c]["name"])}</span></a></li>'
        for c in ORDER)
    codes = ", ".join(f'"{c}"' for c in ORDER)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>Vocabulary Games for Kids — Support</title>
  <meta name="description" content="Support and privacy policy of Vocabulary Games for Kids, a language-learning app for children aged 6 to 8, in 13 languages.">
  <link rel="canonical" href="{BASE}">
  <link rel="icon" href="favicon.png">
  <link rel="apple-touch-icon" href="apple-touch-icon.png">
  <link rel="stylesheet" href="styles.css">
  <script>
    // Opens the page in the browser's language; "?choose" keeps this chooser.
    (function () {{
      if (location.search.indexOf("choose") >= 0) return;
      var codes = [{codes}];
      var wanted = (navigator.languages || [navigator.language || "en"]);
      for (var i = 0; i < wanted.length; i++) {{
        var w = String(wanted[i]).toLowerCase();
        var code = /^zh-(hans|cn|sg|my)/.test(w) || w === "zh" ? "zh-hans" : w.split("-")[0];
        if (codes.indexOf(code) >= 0) {{ location.replace(code + "/"); return; }}
      }}
    }})();
  </script>
</head>
<body>
<div class="shell">
  <main class="chooser">
    <section class="hero">
      <img src="icon.jpg" alt="" width="168" height="168">
      <div>
        <h1>Vocabulary Games for Kids</h1>
        <p class="lede">Support · Assistance · Privacy · Confidentialité</p>
      </div>
    </section>
    <ul class="languages">
{cards}
    </ul>
  </main>
  <footer><p>© 2026 Nicolas Dumont · <a href="mailto:{EMAIL}">{EMAIL}</a></p></footer>
</div>
</body>
</html>
"""


def not_found():
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Vocabulary Games for Kids</title>
  <link rel="stylesheet" href="/vocabulaire-support/styles.css">
</head>
<body>
<div class="shell">
  <main class="policy">
    <h1>404</h1>
    <p><a href="/vocabulaire-support/?choose">Vocabulary Games for Kids — Support</a></p>
  </main>
</div>
</body>
</html>
"""


def main():
    for code in ORDER:
        folder = ROOT / code
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(support_page(code), encoding="utf-8")
        (folder / "privacy.html").write_text(privacy_page(code), encoding="utf-8")
    (ROOT / "android").mkdir(exist_ok=True)
    (ROOT / "android" / "index.html").write_text(android_page(), encoding="utf-8")
    (ROOT / "index.html").write_text(chooser(), encoding="utf-8")
    (ROOT / "404.html").write_text(not_found(), encoding="utf-8")
    print(f"{len(ORDER)} languages × 2 pages, index.html and 404.html written in {ROOT}")


if __name__ == "__main__":
    main()

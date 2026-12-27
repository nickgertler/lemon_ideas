"""Build recipes/*.html from the data below.

Usage (from repo root): python3 tools/build_recipes.py
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_V = "6"

RECIPES = [
    {
        "slug": "spicy-lemon-relish",
        "title": "Spicy Lemon Relish",
        "icon": "🌶️",
        "ingredients": {None: [
            "¼ cup salty meyer lemon paste",
            "¼ cup extra-virgin olive oil",
            "1 tablespoon finely chopped cilantro leaves",
            "2 teaspoons finely grated fresh ginger",
            "1 tablespoon maple or light agave syrup",
            "2 to 3 pickled chili peppers, minced",
        ]},
        "steps": [
            "In a small bowl, stir together the lemon paste, olive oil, cilantro, ginger, syrup, and chilies.",
            "Taste and adjust the seasoning as needed.",
            "Spoon over whatever you're serving.",
        ],
    },
    {
        "slug": "salty-lemon-soda",
        "title": "Salty Lemon Soda",
        "icon": "🥤",
        "ingredients": {None: [
            "~1 teaspoon salty meyer lemon paste",
            "1 large glass of chilled sparkling water",
            "Honey, maple syrup, or agave syrup, to taste",
            "Ice",
        ]},
        "steps": [
            "Stir the lemon paste into the sparkling water.",
            "Sweeten with agave syrup to taste.",
            "Serve over ice.",
        ],
    },
    {
        "slug": "lemon-labne-cake",
        "title": "Preserved Lemon and Labne Cake",
        "icon": "🍰",
        "yield": "Makes one 9-inch round cake",
        "ingredients": {
            "For the cake": [
                "1¼ cups (250g) granulated sugar",
                "¾ cup (180g) labne, sour cream, or Greek yogurt",
                "½ cup (110g) neutral oil",
                "¼ cup (80g) salty meyer lemon paste",
                "2 tablespoons (30g) water",
                "2 large eggs, at room temperature",
                "1⅓ cups (180g) all-purpose flour",
                "1 teaspoon baking powder",
                "¼ teaspoon baking soda",
            ],
            "For the glaze": [
                "1 to 2 tablespoons freshly squeezed lemon juice",
                "⅛ teaspoon ground turmeric",
                "1 cup powdered sugar",
                "Pinch of kosher salt",
            ],
        },
        "steps": [
            "Adjust an oven rack to the center position and preheat to 350°F. Coat a 9-inch round cake pan with nonstick cooking spray, line the bottom with a round of parchment, then spray the parchment and set the pan aside.",
            "In a medium bowl, whisk together the sugar, labne, oil, lemon paste, water, and eggs.",
            "In a large bowl, whisk together the flour, baking powder, and baking soda. Whisk the wet mixture into the dry mixture until smooth.",
            "Scrape the batter into the prepared pan and smooth it into an even layer.",
            "Bake for 40 to 45 minutes, until a toothpick comes out free of crumbs.",
            "Let the cake cool in the pan for 10 minutes, then move it to a wire rack to cool completely.",
            "For the glaze, whisk together 1 tablespoon of the lemon juice and the turmeric in a medium bowl, then let it sit for a few minutes to bloom. Whisk in the powdered sugar and salt until smooth, adding more lemon juice as needed until it drizzles easily.",
            "Spread the glaze over the cooled cake and let it drip down the sides. Let it set for 30 minutes before slicing.",
            "Store leftovers in an airtight container at room temperature for up to 2 days.",
        ],
    },
]

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Salty Meyer Lemon Paste</title>
<link rel="icon" type="image/png" href="../images/favicon.png?v=2">
<link rel="stylesheet" href="../style.css?v={css_v}">
</head>
<body>
<div class="wrap">
  <article class="card recipe">
    <a class="back" href="../">&larr; Salty Meyer Lemon Paste</a>
    <h1 class="wordart">{title}</h1>
    <div class="recipe-cols">
      <section class="ingredients">
        <h2>Ingredients</h2>
{yield_html}{ingredients}
      </section>
      <section class="steps">
        <h2>Steps</h2>
        <ol>
{steps}
        </ol>
      </section>
    </div>
    <p class="more">More recipes: {more}</p>
  </article>
</div>
</body>
</html>
"""


def build():
    out = ROOT / "recipes"
    out.mkdir(exist_ok=True)
    for r in RECIPES:
        n = 0
        groups = []
        for heading, items in r["ingredients"].items():
            lines = []
            if heading:
                lines.append(f"        <h3>{escape(heading)}</h3>")
            lines.append("        <ul>")
            for item in items:
                n += 1
                lines.append(f'          <li><label><input type="checkbox"><span>{escape(item)}</span></label></li>')
            lines.append("        </ul>")
            groups.append("\n".join(lines))
        steps = "\n".join(f"          <li>{escape(s)}</li>" for s in r["steps"])
        more = " · ".join(
            f'<a href="{o["slug"]}.html">{escape(o["title"])}</a>' for o in RECIPES if o is not r
        )
        yield_html = f'        <p>{escape(r["yield"])}.</p>\n' if r.get("yield") else ""
        html = PAGE.format(title=escape(r["title"]), css_v=CSS_V, yield_html=yield_html,
                           ingredients="\n".join(groups), steps=steps, more=more)
        (out / f'{r["slug"]}.html').write_text(html)
        print(f'{r["slug"]}: {n} ingredients, {len(r["steps"])} steps')


if __name__ == "__main__":
    build()

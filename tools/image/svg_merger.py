from bs4 import BeautifulSoup

svg_files = [
    "cyan.svg",
    "black.svg",
]

groups = []

base_svg_attrs = None

for i, file in enumerate(svg_files):

    with open(file, "r") as f:
        soup = BeautifulSoup(f.read(), "xml")

    svg_tag = soup.find("svg")

    if i == 0:
        base_svg_attrs = dict(svg_tag.attrs)

    for g in soup.find_all("g"):
        groups.append(str(g))


final_svg = BeautifulSoup(features="xml")

svg = final_svg.new_tag("svg")

for k, v in base_svg_attrs.items():
    svg[k] = v

for g in groups:
    svg.append(BeautifulSoup(g, "xml"))

final_svg.append(svg)

with open("final.svg", "w") as f:
    f.write(str(final_svg))

print("Saved final.svg")
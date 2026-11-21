"""Inject data/geo.json into src/viewer_template.html and write index.html."""
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
tpl = (root / "src" / "viewer_template.html").read_text()
geo = (root / "data" / "geo.json").read_text()
(root / "index.html").write_text(tpl.replace("/*GEO*/null", geo))
print("wrote", root / "index.html")

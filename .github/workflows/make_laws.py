# Downloads BGB, StGB and GG from gesetze-im-internet.de and writes laws.json
import io, json, urllib.request, zipfile
import xml.etree.ElementTree as ET

def flat(e):
    out = e.text or ""
    for c in e:
        if c.tag not in ("FnR", "Footnote"):
            if c.tag in ("P", "DT", "BR", "row"):
                out += "\n"
            out += flat(c)
            if c.tag in ("DT", "entry"):
                out += " "
        out += c.tail or ""
    return out

def parse(data):
    norms = {}
    for norm in ET.fromstring(data).iter("norm"):
        label = (norm.findtext("metadaten/enbez") or "").strip()
        content = norm.find("textdaten/text/Content")
        if content is None or not label.startswith(("§ ", "Art ")):
            continue
        title_el = norm.find("metadaten/titel")
        title = " ".join(flat(title_el).split()) if title_el is not None else ""
        lines = [" ".join(l.split()) for l in flat(content).split("\n")]
        norms[label.split(" ", 1)[1].lower()] = {
            "label": label,
            "title": title,
            "text": "\n".join(l for l in lines if l),
        }
    return norms

if __name__ == "__main__":
    laws = {}
    for name, slug in [("BGB", "bgb"), ("StGB", "stgb"), ("GG", "gg")]:
        url = f"https://www.gesetze-im-internet.de/{slug}/xml.zip"
        with urllib.request.urlopen(url) as response:
            archive = zipfile.ZipFile(io.BytesIO(response.read()))
        xml = next(n for n in archive.namelist() if n.endswith(".xml"))
        laws[name] = parse(archive.read(xml))
        print(name, len(laws[name]), "sections")
    with open("laws.json", "w", encoding="utf-8") as f:
        json.dump(laws, f, ensure_ascii=False)

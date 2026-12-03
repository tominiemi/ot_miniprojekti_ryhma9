import re
import requests
from ot_miniprojekti_ryhma9.reference import Reference


#Mappi kosk doi ja bibtex eri formaateis
TYYPIT = {
    "article-journal": "article",
    "journal-article": "article",
    "paper-conference": "inproceedings", 
    "proceedings-article": "inproceedings",
    "book": "book", 
    "monograph": "book", 
    "edited-book": "book",
}

def get_citation(doi):
    doi = doi.strip().removeprefix("https://doi.org/").removeprefix("doi:").strip()

    if not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
        print("That's not a DOI. It should look like 10.1007/978-3-319-24277-4")
        return None

    try:
        r = requests.get(f"https://doi.org/{doi}",
                            headers={"Accept": "application/vnd.citationstyles.csl+json"},
                            timeout=20)
        r.raise_for_status()
        data = r.json()

        for kentta in ("title", "container-title"):
            teksti = data.get(kentta, "")
            if isinstance(teksti, str):
                data[kentta] = " ".join(re.sub(r"<[^>]+>", "", teksti).split())
    except requests.RequestException as e:
        print(f"Could not fetch DOI: {e}")
        return None

    authors = [f"{a.get('family', '')} {a.get('given', '')}".strip()
                for a in data.get("author", [])]
    year = data.get("issued", {}).get("date-parts", [[None]])[0][0]

    print(f"\n{', '.join(authors)} ({year}). {data.get('title')}. {data.get('container-title', '')}\n")
    if input("Citation looks right? (y/n): ").strip().lower() != "y":
        return None

    try:
        viite = Reference(TYYPIT.get(data.get("type"), ""))
    except ValueError:
        print(f"Unsupported type: {data.get('type')}")
        return None

    kentat = {
        "author": authors,
        "title": data.get("title"),
        "journal": data.get("container-title"),
        "booktitle": data.get("container-title"),
        "publisher": data.get("publisher"),
        "year": year,
    }
    for key, value in kentat.items():
        if key in viite.attributes and value:
            viite.attributes[key] = value if key == "author" else str(value)

    viite.attributes["doi"] = doi
    return viite

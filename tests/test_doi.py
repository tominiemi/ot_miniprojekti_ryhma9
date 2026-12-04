import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import requests
from ot_miniprojekti_ryhma9.doi import get_citation

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent / "src" / "ot_miniprojekti_ryhma9")
)


DOI = "10.1038/nature14539"

ARTIKKELI = {
    "type": "article-journal",
    "title": "Deep <i>learning</i>\n",
    "container-title": "Nature",
    "author": [
        {"family": "LeCun", "given": "Yann"},
        {"family": "Bengio", "given": "Yoshua"},
    ],
    "issued": {"date-parts": [[2015, 5, 27]]},
}


class TestDoi(unittest.TestCase):

    def hae(self, data, doi=DOI, vastaus="y"):
        """Runs get_citation with fake doi.org data and the user's y/n answer."""
        vastaus_mock = Mock()
        vastaus_mock.json.return_value = data

        with patch("ot_miniprojekti_ryhma9.doi.requests.get",
                   return_value=vastaus_mock) as mock_get, \
             patch("builtins.input", return_value=vastaus), \
             patch("builtins.print") as mock_print:
            tulos = get_citation(doi)
        return tulos, mock_get, mock_print

    def test_virheellinen_doi_palauttaa_none(self):
        with patch("ot_miniprojekti_ryhma9.doi.requests.get") as mock_get, \
             patch("builtins.print"):
            tulos = get_citation("ei doi")

        self.assertIsNone(tulos)
        mock_get.assert_not_called()

    def test_verkkovirhe_palauttaa_none(self):
        with patch("ot_miniprojekti_ryhma9.doi.requests.get",
                   side_effect=requests.ConnectionError("ei yhteyttä")), \
             patch("builtins.print") as mock_print:
            tulos = get_citation(DOI)

        self.assertIsNone(tulos)
        mock_print.assert_called_once_with("Could not fetch DOI: ei yhteyttä")

    def test_kayttaja_hylkaa_palauttaa_none(self):
        tulos, _, _ = self.hae(dict(ARTIKKELI, title=["Deep learning"]), vastaus="n")

        self.assertIsNone(tulos)

    def test_tuntematon_tyyppi_palauttaa_none(self):
        tulos, _, mock_print = self.hae(dict(ARTIKKELI, type="dataset"))

        self.assertIsNone(tulos)
        mock_print.assert_any_call("Unsupported type: dataset")

    def test_article_luodaan_oikein(self):
        tulos, mock_get, _ = self.hae(ARTIKKELI, doi=f"https://doi.org/{DOI}")

        mock_get.assert_called_once_with(
            f"https://doi.org/{DOI}",
            headers={"Accept": "application/vnd.citationstyles.csl+json"},
            timeout=20,
        )
        self.assertEqual(tulos.entry_type, "article")
        self.assertEqual(tulos.attributes["author"], ["LeCun Yann", "Bengio Yoshua"])
        self.assertEqual(tulos.attributes["title"], "Deep learning")
        self.assertEqual(tulos.attributes["journal"], "Nature")
        self.assertEqual(tulos.attributes["year"], "2015")
        self.assertEqual(tulos.attributes["doi"], DOI)

    def test_inproceedings_luodaan_oikein(self):
        data = {
            "type": "paper-conference",
            "title": "Deep Residual Learning for Image Recognition",
            "container-title": "CVPR 2016",
            "author": [{"family": "He", "given": "Kaiming"}],
            "issued": {"date-parts": [[2016]]},
        }

        tulos, _, _ = self.hae(data, doi="10.1109/CVPR.2016.90")

        self.assertEqual(tulos.entry_type, "inproceedings")
        self.assertEqual(tulos.attributes["booktitle"], "CVPR 2016")

    def test_book_puuttuva_kentta_jaa_tyhjaksi(self):
        data = {
            "type": "book",
            "title": "ggplot2",
            "author": [{"family": "Wickham", "given": "Hadley"}],
            "issued": {"date-parts": [[2016]]},
        }

        tulos, _, _ = self.hae(data, doi="10.1007/978-3-319-24277-4")

        self.assertEqual(tulos.entry_type, "book")
        self.assertEqual(tulos.attributes["author"], ["Wickham Hadley"])
        self.assertIsNone(tulos.attributes["publisher"])


if __name__ == "__main__":
    unittest.main()

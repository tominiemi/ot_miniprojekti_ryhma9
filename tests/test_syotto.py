import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(
    0,
    str(Path(__file__).parent.parent / "src" / "ot_miniprojekti_ryhma9"),
)

from ot_miniprojekti_ryhma9.syotto import Syote
from ot_miniprojekti_ryhma9.reference import Reference

class TestSyote(unittest.TestCase):

    def luo_testiviite(self, koodi="ABC123"):
        viite = Reference("article")
        viite.set_viitekoodi(koodi)
        viite.add_author("Taavetti")
        viite.set_attribute("title", "Testiartikkeli")
        viite.set_attribute("journal", "Testilehti")
        viite.set_attribute("year", "2025")
        self.s.viitteet.append(viite)
        return viite

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.tiedosto = Path(self.tmp.name) / "testViitteet.json"
        self.s = Syote()

    def tearDown(self):
        self.tmp.cleanup()

    def test_lataa_viitteet(self):
        self.tiedosto.write_text(json.dumps({
            "viite1": {
                "type": "article",
                "author": "Smith",
                "title": "Foo",
                "journal": "J",
                "year": "2020",
            }
        }), encoding="utf-8")

        self.s.lataa_viitteet(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 1)
        viite = self.s.viitteet[0]
        self.assertEqual(viite.entry_type, "article")
        self.assertEqual(viite.attributes["author"], "Smith")
        self.assertEqual(viite.viitekoodi, "viite1")

    def test_lataa_puuttuva_tiedosto(self):
        ei_ole = Path(self.tmp.name) / "ei_ole.json"

        self.s.lataa_viitteet(ei_ole)

        self.assertEqual(self.s.viitteet, [])


    def test_new(self):
        with patch("builtins.input", side_effect=[
            "new",
            "article",
            "viite1",
            "Smith",
            "Foo",
            "J",
            "2020",
            "",
            "",
            "",
            "",
            "",
            "exit",
            "y"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

        data = json.loads(self.tiedosto.read_text(encoding="utf-8"))

        self.assertEqual(len(data), 1)
        self.assertEqual(data["viite1"]["type"], "article")
        self.assertEqual(data["viite1"]["author"], ["Smith"])
        self.assertEqual(data["viite1"]["title"], "Foo")
        self.assertEqual(data["viite1"]["journal"], "J")
        self.assertEqual(data["viite1"]["year"], "2020")

    def test_virheellinen_new(self):
        with patch("builtins.input", side_effect=[
            "new",
            "invalid",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_called_once_with(
            "Virhe: Tuntematon BibTeX tyyppi: invalid"
        )

    def test_new_duplicate_viitekoodi(self):
        self.luo_testiviite("ABC123")

        with patch("builtins.input", side_effect=[
            "new article",
            "ABC123",
            "DEF456",
            "Smith",
            "Foo",
            "Journal",
            "2025",
            "",
            "",
            "",
            "",
            "",
            "exit",
            "n"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call("Reference code already exists!")
        self.assertEqual(len(self.s.viitteet), 2)
        self.assertEqual(self.s.viitteet[1].viitekoodi, "DEF456")


    def test_new_cancel_type(self):
        with patch("builtins.input", side_effect=[
            "new",
            "cancel",
            "exit"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 0)


    def test_new_cancel_reference_code(self):
        with patch("builtins.input", side_effect=[
            "new article",
            "cancel",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 0)
        mock_print.assert_any_call("Cancelled creating a new citation\n")


    def test_new_cancel_attribute(self):
        with patch("builtins.input", side_effect=[
            "new article",
            "ABC123",
            "Smith",
            "cancel",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 0)
        mock_print.assert_any_call("Cancelled creating a new citation\n")

    def test_new_cancel_author(self):
        with patch("builtins.input", side_effect=[
            "new article",
            "ABC123",
            "cancel",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 0)

        mock_print.assert_any_call(
            "Cancelled creating a new citation\n"
        )

    def test_new_book_author_alternative(self):
        with patch("builtins.input", side_effect=[
            "new book",
            "ABC123",
            "author",
            "Smith",
            "My Book",
            "Publisher",
            "2025",
            "", "", "", "", "", "", "",
            "exit",
            "n"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

        viite = next(v for v in self.s.viitteet if v.viitekoodi == "ABC123")

        self.assertEqual(viite.attributes["author"], ["Smith"])

    def test_new_book_editor_alternative(self):
        with patch("builtins.input", side_effect=[
            "new book",
            "ABC123",
            "editor",
            "Smith",
            "My Book",
            "Publisher",
            "2025",
            "", "", "", "", "", "", "", 
            "exit",
            "n"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

        viite = next(v for v in self.s.viitteet if v.viitekoodi == "ABC123")

        self.assertEqual(viite.attributes["editor"], ["Smith"])

    def test_new_book_invalid_author_editor_choice(self):
        with patch("builtins.input", side_effect=[
            "new book",
            "ABC123",
            "wrong",
            "author",
            "Smith",
            "My Book",
            "Publisher",
            "2025",
            "", "", "", "", "", "", "",
            "exit",
            "n"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        tulosteet = [
            str(call) for call in mock_print.call_args_list
        ]

        self.assertTrue(
            any("Invalid field" in tuloste for tuloste in tulosteet)
        )

    def test_new_book_cancel_author_editor_choice(self):
        with patch("builtins.input", side_effect=[
            "new book",
            "ABC123",
            "cancel",
            "exit",
            "n"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        self.assertFalse(
            any(v.viitekoodi == "ABC123" for v in self.s.viitteet)
        )

        mock_print.assert_any_call("Cancelled creating a new citation\n")
    
    def test_new_book_cancel_author_input(self):
        with patch("builtins.input", side_effect=[
            "new book",
            "ABC123",
            "author",
            "cancel",
            "exit",
            "n"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        self.assertFalse(
            any(v.viitekoodi == "ABC123" for v in self.s.viitteet)
        )

        mock_print.assert_any_call("Cancelled creating a new citation\n")

    def test_new_book_multiple_authors(self):
        with patch("builtins.input", side_effect=[
            "new book",
            "ABC123",
            "author",
            "Smith, Doe, Brown",
            "My Book",
            "Publisher",
            "2025",
            "", "", "", "", "", "", "",
            "exit",
            "n"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

        viite = next(v for v in self.s.viitteet if v.viitekoodi == "ABC123")

        self.assertEqual(
            viite.attributes["author"],
            ["Smith", "Doe", "Brown"]
        )

    def test_new_inbook_chapter_alternative(self):
        with patch("builtins.input", side_effect=[
            "new inbook",
            "ABC123",
            "author",
            "Smith",
            "My Book",
            "chapter",
            "5",
            "Publisher",
            "2025",
            "", "", "", "", "", "", "", "",
            "exit",
            "n"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

        viite = next(
            v for v in self.s.viitteet
            if v.viitekoodi == "ABC123"
        )

        self.assertEqual(viite.attributes["author"], ["Smith"])
        self.assertEqual(viite.attributes["chapter"], "5")

    def test_new_inbook_cancel_chapter_input(self):
        with patch("builtins.input", side_effect=[
            "new inbook",
            "ABC123",
            "author",
            "Smith",
            "My Book",
            "chapter",
            "cancel",
            "exit",
            "n"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        self.assertFalse(
            any(v.viitekoodi == "ABC123" for v in self.s.viitteet)
        )

        mock_print.assert_any_call(
            "Cancelled creating a new citation\n"
        )

    def test_edit(self):
        self.tiedosto.write_text(json.dumps({
            "ABC123": {
                "type": "article",
                "author": ["Taavetti"],
                "title": "Artikkelin Artikkeli",
                "journal": "Maaginen lehdistö",
                "year": "1999"
            }
        }),encoding="utf-8")

        self.s.lataa_viitteet(self.tiedosto)

        with patch("builtins.input", side_effect=[
            "edit ABC123",
            "Pertti",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "exit",
            "y"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

            data = json.loads(self.tiedosto.read_text(encoding="utf-8"))

            self.assertEqual(data["ABC123"]["type"], "article")
            self.assertEqual(data["ABC123"]["author"], ["Pertti"])
            self.assertEqual(data["ABC123"]["title"], "Artikkelin Artikkeli")
            self.assertEqual(data["ABC123"]["journal"], "Maaginen lehdistö")
            self.assertEqual(data["ABC123"]["year"], "1999")
    
    def test_edit_yksittainen_attribuutti(self):
        self.luo_testiviite()

        with patch("builtins.input", side_effect=[
            "edit ABC123 title",
            "Uusi otsikko",
            "exit",
            "y"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

        data = json.loads(self.tiedosto.read_text(encoding="utf-8"))

        self.assertEqual(
            data["ABC123"]["title"],
            "Uusi otsikko"
        )

        self.assertEqual(
            data["ABC123"]["author"],
            ["Taavetti"]
        )

    def test_edit_tuntematon_viitekoodi(self):
        with patch("builtins.input", side_effect=[
            "edit EI_OLE",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Reference code 'EI_OLE' not found"
        )

    def test_edit_tuntematon_attribuutti(self):
        self.luo_testiviite()

        with patch("builtins.input", side_effect=[
            "edit ABC123 tuntematon",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Attribute 'tuntematon' not found"
        )

    def test_edit_virheellinen_kaytto(self):
        with patch("builtins.input", side_effect=[
            "edit",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Usage: edit [code] or edit [code] [attribute]"
        )

    
    def test_list_kaikki_viitteet(self):
        self.luo_testiviite("ABC123")
        self.luo_testiviite("DEF456")

        with patch("builtins.input", side_effect=[
            "list",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        tuloste = " ".join(
            str(call) for call in mock_print.call_args_list
        )

        self.assertIn("ABC123", tuloste)
        self.assertIn("DEF456", tuloste)

    def test_list_tyhjalla_listalla(self):
        with patch("builtins.input", side_effect=[
            "list",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_called()

    def test_list_type_book(self):
        kirja = Reference("book")
        kirja.set_viitekoodi("BOOK123")
        kirja.set_attribute("title", "Kirja")
        self.s.viitteet.append(kirja)

        self.luo_testiviite("ARTICLE123")

        with patch("builtins.input", side_effect=[
            "list type:book",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        tuloste = " ".join(
            str(call) for call in mock_print.call_args_list
        )

        self.assertIn("BOOK123", tuloste)
        self.assertNotIn("ARTICLE123", tuloste)

    def test_list_author(self):
        self.luo_testiviite()

        with patch("builtins.input", side_effect=[
            "list author:taavetti",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        tuloste = " ".join(
            str(call) for call in mock_print.call_args_list
        )

        self.assertIn("ABC123", tuloste)

    def test_list_osittainen_haku(self):
        self.luo_testiviite()

        with patch("builtins.input", side_effect=[
            "list title:artikkeli",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        tuloste = " ".join(
            str(call) for call in mock_print.call_args_list
        )

        self.assertIn("ABC123", tuloste)

    def test_list_kirjainkoko(self):
        self.luo_testiviite()

        with patch("builtins.input", side_effect=[
            "list author:TAAVETTI",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        tuloste = " ".join(
            str(call) for call in mock_print.call_args_list
        )

        self.assertIn("ABC123", tuloste)

    def test_list_ei_tuloksia(self):
        self.luo_testiviite()

        with patch("builtins.input", side_effect=[
            "list author:pekka",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "No citations found with author:pekka"
        )

    def test_list_tuntematon_attribuutti(self):
        self.luo_testiviite()

        with patch("builtins.input", side_effect=[
            "list unknown:test",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "No citations found with unknown:test"
        )

    def test_list_tags(self):
        self.luo_testiviite()

        with patch("builtins.input", side_effect=[
            "list tags",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call("---------------------------------------")

        self.assertEqual(
            mock_print.call_args_list.count(
                unittest.mock.call("---------------------------------------")
            ),
            2
        )

    def test_list_puuttuva_hakusana(self):
        with patch("builtins.input", side_effect=[
            "list author:",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Usage: list [attribute]:[search term]"
        )

    def test_list_tuntematon_komento(self):
        with patch("builtins.input", side_effect=[
            "list something",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Unknown list command. Try 'list' or 'list attribute:value'."
        )


    
    
    #delete
    def test_delete_viitekoodilla(self):
        self.luo_testiviite("ABC123")

        with patch("builtins.input", side_effect=[
            "delete ABC123",
            "exit",
            "y"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 0)
        self.assertTrue(self.tiedosto.exists())

        data = json.loads(self.tiedosto.read_text(encoding="utf-8"))
        self.assertNotIn("ABC123", data)

    def test_delete_numerolla(self):
        self.luo_testiviite("ABC123")
        self.luo_testiviite("DEF456")

        with patch("builtins.input", side_effect=[
            "delete",
            "1",
            "exit",
            "y"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 1)
        self.assertEqual(self.s.viitteet[0].viitekoodi, "DEF456")

        data = json.loads(self.tiedosto.read_text(encoding="utf-8"))
        self.assertNotIn("ABC123", data)
        self.assertIn("DEF456", data)

    def test_delete_cancel(self):
        self.luo_testiviite("ABC123")

        with patch("builtins.input", side_effect=[
            "delete",
            "0",
            "exit"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 1)
        self.assertFalse(self.s.unsaved)

    def test_delete_virheellinen_numero(self):
        self.luo_testiviite("ABC123")

        with patch("builtins.input", side_effect=[
            "delete",
            "abc",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 1)
        self.assertFalse(self.s.unsaved)

        mock_print.assert_any_call(
            "No number given, or it was faulty, no citation was deleted"
        )

    def test_delete_indeksi_ei_loytynyt(self):
        self.luo_testiviite("ABC123")

        with patch("builtins.input", side_effect=[
            "delete",
            "5",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 1)
        self.assertFalse(self.s.unsaved)

        mock_print.assert_any_call("Index not found :(")

    def test_delete_tuntematon_viitekoodi(self):
        self.luo_testiviite("ABC123")

        with patch("builtins.input", side_effect=[
            "delete EI_OLE",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 1)
        self.assertFalse(self.s.unsaved)

        mock_print.assert_any_call(
            "Reference code doesnt refer to an existing citation, nothing was deleted."
        )


#help test
    def test_help(self):
        with patch("builtins.input", side_effect=[
            "help",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Available commands: types / new / list / delete / edit / exit / bibtex / tag / save\n"
        )


    def test_help_help(self):
        with patch("builtins.input", side_effect=[
            "help help",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Lists all available commands, (help [command]) prints specific commands info\n"
        )


    def test_help_new(self):
        with patch("builtins.input", side_effect=[
            "help new",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Start adding a new citation (new [type])\n"
        )


    def test_help_list(self):
        with patch("builtins.input", side_effect=[
            "help list",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Gives list of all existing citations\nlist tags lists tags and citations tagged with them"
        )


    def test_help_delete(self):
        with patch("builtins.input", side_effect=[
            "help delete",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Delete a citation by delete, then selecting the correct index from the printed list\n"
            "or by delete [reference code]\n"
        )


    def test_help_edit(self):
        with patch("builtins.input", side_effect=[
            "help edit",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Edit an existing citation (edit [Reference code])\n"
            "Asks for info again, type updated info, press enter to move next\n"
            "Just press enter, if you dont want to change the field\n"
        )


    def test_help_exit(self):
        with patch("builtins.input", side_effect=[
            "help exit",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Closes and shuts down the application,\nall additions are automatically saved.\n"
        )


    def test_help_types(self):
        with patch("builtins.input", side_effect=[
            "help types",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Gives a list of the available types of citations\n"
        )


    def test_help_bibtex(self):
        with patch("builtins.input", side_effect=[
            "help bibtex",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Creates .bib file from current citations"
        )


    def test_help_tag(self):
        with patch("builtins.input", side_effect=[
            "help tag",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Group citations by category by giving them a tag. (tag [code] [name] )\n"
        )


    def test_help_save(self):
        with patch("builtins.input", side_effect=[
            "help save",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "save current modifications\n"
        )

    def test_help_doi(self):
        with patch("builtins.input", side_effect=[
            "help doi",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "\nAdd citation by doi\n\nUsage: doi https://doi.org/10.1112/jlms/s2-7.4.709\n"
            "or\ndoi 10.1112/jlms/s2-7.4.709\n"
        )

    def test_help_unknown_command(self):
        with patch("builtins.input", side_effect=[
            "help unknown",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Try again, no such command found!\n"
        )


    def test_tag(self):
        self.luo_testiviite("ABC123")

        with patch("builtins.input", side_effect=[
            "tag ABC123 science",
            "exit",
            "y"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        viite = self.s.viitteet[0]

        self.assertIn("science", viite.get_tags())
        self.assertTrue(self.tiedosto.exists())

        mock_print.assert_any_call(
            "Tag: ", "science", " set for citation: ", "ABC123"
        )


    def test_tag_virheellinen_kaytto(self):
        self.luo_testiviite("ABC123")

        with patch("builtins.input", side_effect=[
            "tag ABC123",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        mock_print.assert_any_call(
            "Usage: tag [code] [tag]"
        )

        self.assertFalse(self.s.unsaved)


    def test_tag_tuntematon_viitekoodi(self):
        self.luo_testiviite("ABC123")

        with patch("builtins.input", side_effect=[
            "tag EI_OLE science",
            "exit"
        ]):
            with patch("builtins.print") as mock_print:
                self.s.kysy_syotetta(self.tiedosto)

        self.assertEqual(len(self.s.viitteet), 1)
        self.assertEqual(self.s.viitteet[0].get_tags(), [])
        self.assertFalse(self.s.unsaved)


    def test_tag_tallennetaan(self):
        self.luo_testiviite("ABC123")

        with patch("builtins.input", side_effect=[
            "tag ABC123 science",
            "exit",
            "y"
        ]):
            self.s.kysy_syotetta(self.tiedosto)

        data = json.loads(self.tiedosto.read_text(encoding="utf-8"))

        self.assertIn("science", data["ABC123"]["tags"])


    #list

    def test_list_unknown_command(self):
        with patch("builtins.input", side_effect=[
            "list unknown",
            "exit"
        ]):
            with patch.object(self.s.list_obj, "listaa") as mock_list:
                with patch.object(self.s.list_obj, "listaa_tagit") as mock_tags:
                    self.s.kysy_syotetta(self.tiedosto)

        mock_list.assert_not_called()
        mock_tags.assert_not_called()

    #types
    def test_types(self):
        with patch("builtins.input", side_effect=["types", "exit"]):
            with patch.object(self.s.list_obj, "types") as mock_types:
                self.s.kysy_syotetta(self.tiedosto)

        mock_types.assert_called_once()

    #bibtex
    def test_bibtex(self):
        self.luo_testiviite()

        with patch("builtins.input", side_effect=["bibtex", "exit"]):
            with patch.object(self.s, "tallenna_bib") as mock_bib:
                with patch("builtins.print") as mock_print:
                    self.s.kysy_syotetta(self.tiedosto)

        mock_bib.assert_called_once()
        mock_print.assert_any_call("BibTeX file created!")

    def test_tallenna_bib(self):
        self.luo_testiviite()

        bib_file = Path(self.tmp.name) / "test.bib"

        self.s.tallenna_bib(bib_file)

        self.assertTrue(bib_file.exists())

        content = bib_file.read_text(encoding="utf-8")

        self.assertIn("@article", content)
        self.assertIn("Testiartikkeli", content)

    def test_onko_cancel(self):
        with patch("builtins.input", return_value="ABC123"):
            tulos = self.s.onko_cancel("Reference code: ")

        self.assertEqual(tulos, "ABC123")


    def test_onko_cancel_cancel(self):
        with patch("builtins.input", return_value="cancel"):
            tulos = self.s.onko_cancel("Reference code: ")

        self.assertIsNone(tulos)


    def test_onko_cancel_ignores_case(self):
        with patch("builtins.input", return_value="CANCEL"):
            tulos = self.s.onko_cancel("Reference code: ")

        self.assertIsNone(tulos)

    def test_search_by_reference_code(self):
        viite = Reference("article")
        viite.set_viitekoodi("ABC123")
        self.s.viitteet.append(viite)

        tulos = self.s.search_viitteet("abc")

        self.assertEqual(len(tulos), 1)
        self.assertEqual(tulos[0].viitekoodi, "ABC123")

    def test_search_by_entry_type(self):
        viite = Reference("article")
        viite.set_viitekoodi("ABC123")
        self.s.viitteet.append(viite)

        tulos = self.s.search_viitteet("art")

        self.assertEqual(len(tulos), 1)
        self.assertEqual(tulos[0].entry_type, "article")

    def test_search_by_attribute(self):
        viite = Reference("article")
        viite.set_viitekoodi("ABC123")
        viite.set_attribute("title", "Python ohjelmointi")
        self.s.viitteet.append(viite)

        tulos = self.s.search_viitteet("python")

        self.assertEqual(len(tulos), 1)
        self.assertEqual(tulos[0].viitekoodi, "ABC123")

    def test_search_by_author_list(self):
        viite = Reference("article")
        viite.set_viitekoodi("ABC123")
        viite.add_author("John Smith")
        viite.add_author("Jane Doe")
        self.s.viitteet.append(viite)

        tulos = self.s.search_viitteet("jane")

        self.assertEqual(len(tulos), 1)
        self.assertEqual(tulos[0].viitekoodi, "ABC123")

    def test_search_no_results(self):
        viite = Reference("article")
        viite.set_viitekoodi("ABC123")
        viite.set_attribute("title", "Python Programming")
        self.s.viitteet.append(viite)

        tulos = self.s.search_viitteet("Java")

        self.assertEqual(tulos, [])

    def test_search_multiple_results(self):
        viite1 = Reference("article")
        viite1.set_viitekoodi("ABC123")
        viite1.set_attribute("title", "Python Basics")

        viite2 = Reference("book")
        viite2.set_viitekoodi("DEF456")
        viite2.set_attribute("title", "Advanced Python")

        viite3 = Reference("article")
        viite3.set_viitekoodi("GHI789")
        viite3.set_attribute("title", "Java Basics")

        self.s.viitteet.extend([viite1, viite2, viite3])

        tulos = self.s.search_viitteet("python")

        self.assertEqual(len(tulos), 2)
if __name__ == "__main__":
    unittest.main()
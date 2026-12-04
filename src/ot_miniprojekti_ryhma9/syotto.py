import json
from pathlib import Path
from ot_miniprojekti_ryhma9.list import List
from ot_miniprojekti_ryhma9.reference import Reference
from ot_miniprojekti_ryhma9.doi import get_citation

class Syote:
    def __init__(self):
        self.list_obj = List()
        self.viitteet = []
        self.unsaved = False
        

    def tallenna(self, tiedosto="viitteet.json"):
        data = {
            viite.viitekoodi: {"type": viite.entry_type, **viite.attributes, "tags": viite.get_tags()}
            for viite in self.viitteet
        }
        with open(tiedosto, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        self.unsaved = False

    def lataa_viitteet(self, tiedosto="viitteet.json"):
        if not Path(tiedosto).exists():
            return

        with open(tiedosto, "r", encoding="utf-8") as f:
            data = json.load(f)

        for koodi, tiedot in data.items():
            tiedot = dict(tiedot)
            viite = Reference(tiedot.pop("type"))
            viite.viitekoodi = koodi
            tagit = tiedot.pop("tags", [])
            viite.tagit = tagit
            for key, value in tiedot.items():
                viite.attributes[key] = value
            self.viitteet.append(viite)

    def tallenna_bib(self, filename="viitteet.bib"):
        with open(filename, "w", encoding="utf-8") as file:
            for viite in self.viitteet:
                file.write(viite.to_bibtex())
                file.write("\n\n")

    def onko_cancel(self, syote):
        syote = input(syote).strip()

        if syote.lower() == "cancel":
            return None

        return syote

<<<<<<< HEAD
    #Serachia varten
    def search_viitteet(self, haku):
            haku = haku.lower()
            loydetyt = []

            for viite in self.viitteet:
                if haku in viite.viitekoodi.lower() or haku in viite.entry_type.lower():
                    loydetyt.append(viite)
                    continue

                for arvo in viite.attributes.values():

                    if isinstance(arvo, list):
                        arvo = " ".join(str(x) for x in arvo)

                    if haku in str(arvo).lower():
                        loydetyt.append(viite)
                        break

            return loydetyt


=======
>>>>>>> 3392bef49fff02b890486bde0c7424039f367eb9
    def kysy_syotetta(self, tiedosto="viitteet.json"):
        inp = ""
        while inp != "exit":
            inp = input("Give input: ").strip()

            if inp.startswith("list"):
                osat = inp.split()
                command = osat[1] if len(osat) > 1 else ""
                
                if command == "":
                    if self.viitteet:
                        self.list_obj.listaa(self.viitteet)
                    else:
                        print("No citations available.")

                elif command == "tags":
                    print("---------------------------------------")
                    self.list_obj.listaa_tagit(self.viitteet)
                    print("---------------------------------------")

                elif ":" in command:
                    attribuutti, hakusana = command.split(":", 1)

                    if not attribuutti or not hakusana:
                        print("Usage: list [attribute]:[search term]")
                        continue

                    attribuutti = attribuutti.lower()
                    hakusana = hakusana.lower()

                    loydetyt = []

                    for viite in self.viitteet:

                        if attribuutti == "type":
                            arvo = viite.entry_type

                        elif attribuutti in viite.attributes:
                            arvo = viite.attributes[attribuutti]

                        else:
                            continue

                        if isinstance(arvo, list):
                            arvo = " ".join(str(x) for x in arvo)
                        else:
                            arvo = str(arvo)

                        if hakusana in arvo.lower():
                            loydetyt.append(viite)
                    
                    if loydetyt:
                        print(f"Found {len(loydetyt)} citation(s):")
                        self.list_obj.listaa(loydetyt)
                    else:
                        print(f"No citations found with {attribuutti}:{hakusana}")
                
                else: 
                    print("Unknown list command. Try 'list' or 'list attribute:value'.")
            elif inp.startswith("new"):
                cancelled = False 

                osat = inp.split(" ")
                tyyppi = osat[1] if len(osat) > 1 else ""

                if tyyppi == "":
                    tyyppi = self.onko_cancel(
                        "Type cancel to cancel adding new citation\n"
                        "Choose type for new citation "
                        "(E.g inproceedings / article / book): "
                    )
                    if tyyppi is None:
                        continue
                try:
                    viite = Reference(tyyppi)
                except ValueError as e:
                    print(f"Virhe: {e}")
                    continue

                sama_koodi = True
                while sama_koodi:
                    sama_koodi = False
                    inp_viite = self.onko_cancel("Reference code for your citation: ")
                    if inp_viite is None:
                        break

                    for v in self.viitteet:
                        if v.viitekoodi == inp_viite:
                            sama_koodi = True
                    if sama_koodi:
                        print("Reference code already exists!")
                        continue
                if inp_viite is None:
                    print("Cancelled creating a new citation\n")
                    continue
                viite.set_viitekoodi(inp_viite)

                # Kysytään pakolliset attribuutit
                for i in viite.required:

                    if isinstance(i, list):
                        vaihtoehdot = " / ".join(i)
                        print(f"Choose one of the following: {vaihtoehdot}")

                        while True:
                            valinta = self.onko_cancel("Field: ")

                            if valinta is None:
                                cancelled = True
                                break

                            if valinta in i:
                                break

                            print("Invalid field. Choose:", vaihtoehdot)

                        if cancelled:
                            break

                        if valinta in ("author","editor"):
                            syote = self.onko_cancel(
                            f"Enter {valinta}(s) Last name First name, separated by comma: "
                            )

                            if syote is None:
                                cancelled = True
                                break

                            henkilot = syote.split(",")
                            for henkilo in henkilot:
                                henkilo = henkilo.strip()
                                if henkilo:
                                    if valinta =="author":
                                        viite.add_author(henkilo)
                                    else:
                                        viite.add_editor(henkilo)

                        else:
                            syote = self.onko_cancel(f"{valinta}: ")

                            if syote is None:
                                cancelled = True
                                break

                            viite.set_attribute(valinta, syote)

                    elif i == "author":
                        syote = self.onko_cancel(
                            "Enter author(s) Last name First name, separated by comma: "
                        )

                        if syote is None:
                            cancelled = True
                            break

                        authors = syote.split(",")
                        for author in authors:
                            author = author.strip()
                            if author:
                                viite.add_author(author)

                    else:

                        syote = self.onko_cancel(i + ": ")

                        if syote is None:
                            cancelled = True
                            break

                        viite.set_attribute(i, syote)        

                          
                if cancelled:
                    print("Cancelled creating a new citation\n")
                    continue 
                for i in viite.optional:
                    syote = self.onko_cancel(
                    f"{i} (optional, press Enter to skip, or type cancel): "
                    )

                    if syote is None:
                        cancelled = True
                        break

                    if syote:
                        viite.set_attribute(i, syote)

                if cancelled:
                    print("Cancelled creating a new citation\n")
                    continue

                # Tallennetaan uusi viite
                self.unsaved = True
                self.viitteet.append(viite)
                self.tallenna(tiedosto) 
                print("Created new citation")

            elif inp.startswith("doi"):
                osat = inp.split()
                if len(osat) == 1:
                    print("Usage: doi https://doi.org/10.1112/jlms/s2-7.4.709")
                    continue
                doi = osat[1]
                response = get_citation(doi)
                if response is None:
                    continue

                while True:
                    koodi = self.onko_cancel("Reference code for your citation: ")
                    if koodi is None:
                        break
                    if any(v.viitekoodi == koodi for v in self.viitteet):
                        print("Viitekoodi löytyy jo!")
                        continue
                    break

                response.set_viitekoodi(koodi)
                self.viitteet.append(response)
                self.unsaved = True
                print("New citation added!")

            elif inp.startswith("search"):
                osat = inp.split(maxsplit=1)
                etsittava = osat[1] if len(osat) > 1 else ""

                if not etsittava:
                    print("Usage: search [search term]")
                    continue

                loydetyt = self.search_viitteet(etsittava)

                if loydetyt:
                    print(f"Found {len(loydetyt)} citation(s):")
                    self.list_obj.listaa(loydetyt)
                else:
                    print(f"No citations found containing '{etsittava}'.")


           

            elif inp.startswith("delete"):
                osat = inp.split(" ")
                poistettava = osat[1] if len(osat) > 1 else ""

                match poistettava:
                    case "":
                        print("which one to delete? (0 to cancel)")
                        for ind, v in enumerate(self.viitteet):
                            print(ind+1, ":", v.viitekoodi)
                        try:

                            del_inp = int(input("Number: "))
                            if del_inp == 0:
                                continue
                            if del_inp > len(self.viitteet) or del_inp < 0:
                                print("Index not found :(")
                                continue

                            for ind, v in enumerate(self.viitteet):
                                if del_inp == ind+1:
                                    print(v.viitekoodi, " deleted")
                                    self.viitteet.pop(ind)
                            self.unsaved = True
                            self.tallenna(tiedosto)
                            
                            print("---------------------------------------")
                        except ValueError:
                            print("No number given, or it was faulty, no citation was deleted")
                    case _:
                        poistettu = False

                        for ind, v in enumerate(self.viitteet):
                            if poistettava == v.viitekoodi:
                                self.viitteet.pop(ind)
                                self.unsaved = True
                                poistettu = True
                                self.tallenna(tiedosto)
                                print(v.viitekoodi, " deleted")

                        if not poistettu:
                            print("Reference code doesnt refer to an existing citation, nothing was deleted.")

            elif inp == "types":
                self.list_obj.types()

            elif inp.startswith("edit"):
                osat = inp.split()
                #osat = inp.split(maxsplit=1)

                if len(osat) < 2 or len(osat) > 3:
                    print("Usage: edit [code] or edit [code] [attribute]")
                    continue

                viitekoodi = osat[1]

                viite = next(
                    (v for v in self.viitteet if v.viitekoodi == viitekoodi),
                    None
                )

                if viite is None:
                    print(f"Reference code '{viitekoodi}' not found")
                    continue

                attribuutti = osat[2] if len(osat) == 3 else None

                if attribuutti and attribuutti not in viite.attributes:
                    print(f"Attribute '{attribuutti}' not found")
                    continue

                print("\nEdit reference:")
                print(f"Code: '{viite.viitekoodi}'")
                print(f"Type: {viite.entry_type}\n")
                self.list_obj.listaa_yksi(viite)

                if attribuutti:
                    muokattavat = {attribuutti: viite.attributes[attribuutti]}
                else:
                    muokattavat = viite.attributes
                

                for key, value in muokattavat.items():
                    # Ohitetaan vaihtoehtoinen kenttä, jos toinen vaihtoehto on jo valittu
                    ohita = False

                    for kentta in viite.required + viite.optional:
                        if isinstance(kentta, list) and key in kentta:
                            toinen_valittu = any(
                                viite.attributes.get(vaihtoehto)
                                for vaihtoehto in kentta
                                    if vaihtoehto != key
                            )

                            if toinen_valittu:
                                ohita = True

                    if ohita:
                        continue
                    # Muutetaan kirjoittaja- ja toimittajalistat tekstiksi
                    if key in ("author", "editor") and isinstance(value, list):
                        value = ", ".join(value)

                    # Ohitetaan tyhjät valinnaiset kentät massamuokkauksessa
                    if (
                        attribuutti is None
                        and key in viite.optional
                        and value in (None, "", [])
                    ):
                        continue

                    uusi_arvo = input(f"{key} [{value}]: ")

                    if uusi_arvo.strip():
                        if key in ("author", "editor"):
                            henkilot = [
                                h.strip()
                                for h in uusi_arvo.split(",")
                                if h.strip()
                            ]
                            viite.attributes[key] = henkilot
                        else:
                            viite.set_attribute(key, uusi_arvo)

                self.unsaved = True
                self.tallenna(tiedosto)
                print("\nReference updated")

            elif inp.startswith("tag"):
                osat = inp.split()
                if len(osat) != 3:
                    print("Usage: tag [code] [tag]")
                    continue
                viitekoodi = osat[1]
                tagi = osat[2]
                for viite in self.viitteet:
                    if viite.get_viitekoodi()==viitekoodi:
                        viite.set_tag(tagi)
                        self.unsaved = True
                        self.tallenna(tiedosto)
                        print("Tag: ",tagi," set for citation: ",viite.get_viitekoodi())

            elif inp == "bibtex":
                self.tallenna_bib()
                print("BibTeX file created!")

            elif inp.startswith("help"):
                osat = inp.split(" ")
                command = osat[1] if len(osat) > 1 else ""

                match command:
                    case "":
                        print("Available commands: types / new / list / delete / edit / exit / bibtex / tag / save\n")
                    case "help":
                        print("Lists all available commands, (help [command]) prints specific commands info\n")
                    case "new":
                        print("Start adding a new citation (new [type])\n")
                    case "list":
                        print("Gives list of all existing citations\nlist tags lists tags and citations tagged with them")
                    case "delete":
                        print("Delete a citation by delete, then selecting the correct index from the printed list\n"
                        "or by delete [reference code]\n")
                    case "edit":
                        print("Edit an existing citation (edit [Reference code])\n" \
                        "Asks for info again, type updated info, press enter to move next\n" \
                        "Just press enter, if you dont want to change the field\n")
                    case "exit":
                        print("Closes and shuts down the application,\nall additions are automatically saved.\n")
                    case "types":
                        print("Gives a list of the available types of citations\n")
                    case "bibtex":
                        print("Creates .bib file from current citations")
                    case "tag":
                        print("Group citations by category by giving them a tag. (tag [code] [name] )\n")
                    case "doi":
                        print("\nAdd citation by doi\n\nUsage: doi https://doi.org/10.1112/jlms/s2-7.4.709\n" \
                        "or\ndoi 10.1112/jlms/s2-7.4.709\n")
                    case "save":
                        print("save current modifications\n")
                    case _:
                        print("Try again, no such command found!\n")

            elif inp == "save":
                self.tallenna(tiedosto)
                print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
                print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
                print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!   Changes saved!   !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")                
                print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
                print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")

                

        if self.unsaved:
            talleennetaanko = input("Do you want to save? (y/n): ")

            if talleennetaanko.strip() == "y":
                self.tallenna(tiedosto)



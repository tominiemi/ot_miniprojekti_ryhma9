from ot_miniprojekti_ryhma9.syotto import Syote

def main():
    print("LaTeX-based citation application!\n \n" \
    "Commands you can use:\n \n" \
    "help      - Lists all available commands\n"
    "          You can type help [command] for help with specific command\n" \
    "list      - Gives list of all existing citations\n" \
    "list tags - Lists tagged citations\n" \
    "types     - Gives a list of the available types of citations\n"
    "new       - Start adding a new citation (new TYPE)\n" \
    "tag       - Add tag for citation\n" \
    "edit      - Edit an existing citaton (edit [reference code])\n"
    "bibtex    - Create .bib file from current citations \n" \
    "delete    - Delete a citation by index\n"
    "doi       - Add new citation by doi code\n"
    "search    - Search current citations by patterns\n"
    "exit      - Closes and shuts down the application,\n         all additions are automatically saved. \n \n")
    "search    - Search [what you want to search], gives you list of citations that include your search term\n"

    s = Syote()
    s.lataa_viitteet()
    s.kysy_syotetta()

if __name__ == "__main__": #pragma: no cover
    main()

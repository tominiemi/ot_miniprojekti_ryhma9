*** Settings ***
Resource  resource.robot
Library     OperatingSystem

*** Test Cases ***
New Reference Lists Multiple Authors Alphabetically
    Syote New    book    Martin09    Robert, Martin    Kalle    Clean Code    Prentice Hall    2008
    Syote List
    Output Should Contain    Martin09: Martin, Robert (2008). Clean Code. Prentice Hall.

Edit Reference All Fields
    Syote New    book    Martin09    Robert, Martin    Kalle    Clean Code    Prentice Hall    2008
    Syote List
    Output Should Contain    Martin09: Martin, Robert (2008). Clean Code. Prentice Hall.
    Syote Edit All   Martin09    Pasi, Antti    ${EMPTY}    ${EMPTY}    ${EMPTY}    ${EMPTY}    
    Syote List
    Output Should Contain    Martin09: Antti, Pasi (2008). Clean Code. Prentice Hall.

Edit Reference Single Field
    Syote New    book    Martin09    Robert, Martin    Kalle    Clean Code    Prentice Hall    2008
    Syote List
    Output Should Contain    Martin09: Martin, Robert (2008). Clean Code. Prentice Hall.
    Syote Edit Single   Martin09    year    1923
    Output Should Contain    Reference updated
    Syote List
    Output Should Contain    Martin09: Martin, Robert (1923). Clean Code. Prentice Hall.

Delete Reference By Index
    Syote New    book    Martin09    Robert, Martin    Kalle    Clean Code    Prentice Hall    2008
    Syote New    book    muumikirja    Jansson, Tove    Petri    Muumit Kouvolassa    Ottava    2003
    Syote List
    Output Should Contain    Martin09: Martin, Robert (2008). Clean Code. Prentice Hall.
    Output Should Contain    muumikirja: Jansson, Tove (2003). Muumit Kouvolassa. Ottava.
    Syote Delete With Index   2
    Syote List
    Output Should Contain    Martin09: Martin, Robert (2008). Clean Code. Prentice Hall.
    Syote Delete With Index   1
    Syote List
    Output Should Contain    ${EMPTY}

Delete Reference By Code
    Syote New    book    Martin09    Robert, Martin    Kalle    Clean Code    Prentice Hall    2008
    Syote List
    Output Should Contain    Martin09: Martin, Robert (2008). Clean Code. Prentice Hall.
    Syote Delete With Ref    Martin09
    Output Should Contain    ${EMPTY}

Create Bibtex File From References
    Syote New    book    Martin09    Robert, Martin    Kalle    Clean Code    Prentice Hall    2008
    Syote List
    Output Should Contain    Martin09: Martin, Robert (2008). Clean Code. Prentice Hall.
    Syote Bibtex
    Output Should Contain    BibTeX file created!
    File Should Exist    viitteet.bib
    ${sisalto}=    Get File    viitteet.bib
    Should Contain    ${sisalto}    @book{Martin09,
    Should Contain    ${sisalto}    author = {Robert and Martin}
    Should Contain    ${sisalto}    editor = {Kalle}
    Should Contain    ${sisalto}    title = {Clean Code}
    Should Contain    ${sisalto}    publisher = {Prentice Hall}
    Should Contain    ${sisalto}    year = {2008}
    [Teardown]    Remove File    viitteet.bib


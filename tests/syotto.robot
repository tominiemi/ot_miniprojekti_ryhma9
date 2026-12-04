*** Settings ***
Resource    resource.robot

*** Variables ***
${MARTIN_LINE}            Martin09: Martin, Robert (2008). Clean Code. Prentice Hall.
${MUUMIKIRJA_LINE}        muumikirja: Jansson, Tove (2003). Muumit Kouvolassa. Ottava.
${MUUMIARTIKKELI_LINE}    muumiartikkeli: Johannes Petri, Suvinen Milla (2011). Muumien lumoisuus. Medicine & Health.
${DOI_CITATION}           Erickson John S., Lannom Laurence W. (2017). In Memoriam: Dr. Norman Paskin, Founding Director, International DOI Foundation Visionary Pioneer of Reference Linking, Metadata and Persistent Identifier Infrastructure. Data Science Journal

*** Test Cases ***
New Reference Lists Multiple Authors Alphabetically
    Add Clean Code Book
    Syote List
    Output Should Contain    ${MARTIN_LINE}

List Is Empty Without References
    Syote List
    Output Should Contain    No citations available.

Edit Reference All Fields
    Add Clean Code Book
    Syote List
    Output Should Contain    ${MARTIN_LINE}
    #Edit Author Only    Martin09    Pasi, Antti
    Syote Edit All    Martin09    Antti, Pasi    Clean Code 2    ${EMPTY}    1924    ${EMPTY}    ${EMPTY}    ${EMPTY}    ${EMPTY}    ${EMPTY}    ${EMPTY}    ${EMPTY}
    Syote List
    Output Should Contain    Martin09: Antti, Pasi (1924). Clean Code 2. Prentice Hall.

Edit Reference Single Field
    Add Clean Code Book
    Syote Edit Single    Martin09    year    1923
    Output Should Contain    Reference updated
    Syote List
    Output Should Contain    Martin09: Martin, Robert (1923). Clean Code. Prentice Hall.

Edit Unknown Reference Code
    Syote Edit All    EI_OLE
    Output Should Contain    Reference code 'EI_OLE' not found

Delete Reference By Index
    Add Clean Code Book
    Add Muumikirja
    Syote List
    Output Should Contain    ${MARTIN_LINE}
    Output Should Contain    ${MUUMIKIRJA_LINE}
    Syote Delete With Index    2
    Syote List
    Output Should Contain    ${MARTIN_LINE}
    Syote Delete With Index    1
    Syote List
    Output Should Contain    No citations available.

Delete Reference By Code
    Add Clean Code Book
    Syote Delete With Ref    Martin09
    Output Should Contain    deleted
    Syote List
    Output Should Contain    No citations available.

Delete Unknown Reference Code
    Add Clean Code Book
    Syote Delete With Ref    EI_OLE
    Output Should Contain    Reference code doesnt refer to an existing citation, nothing was deleted.
    Syote List
    Output Should Contain    ${MARTIN_LINE}

New Reference With Unknown Type Is Rejected
    Syote New Type Only    invalid
    Output Should Contain    Error: Unknown BibTeX type: invalid
    Syote List
    Output Should Contain    No citations available.

New Reference With Duplicate Code Is Rejected
    Add Clean Code Book
    Syote New    book    Martin09    Martin10    author    Meikalainen, Matti    Toinen Kirja    Otava    2010
    Output Should Contain    Reference code already exists!
    Syote List
    Output Should Contain    ${MARTIN_LINE}
    Output Should Contain    Martin10:

Cancel Adding New Reference
    Syote New    book    Martin09    cancel
    Output Should Contain    Cancelled creating a new citation
    Syote List
    Output Should Contain    No citations available.

Add New Reference With Optional Values
    Input Optional    volume    12
    Input Optional    number    3
    Input Optional    pages    45-67
    Add Muumiartikkeli
    Syote List
    Output Should Contain    muumiartikkeli: Johannes Petri, Suvinen Milla (2011). Muumien lumoisuus. Medicine & Health, 12(3), 45-67.

Create Bibtex File From References
    Add Clean Code Book
    Syote Bibtex
    Output Should Contain    BibTeX file created!
    Bib File Should Exist
    ${sisalto}=    Get Bib File
    Should Contain    ${sisalto}    @book{Martin09,
    Should Contain    ${sisalto}    author = {Robert and Martin}
    Should Contain    ${sisalto}    title = {Clean Code}
    Should Contain    ${sisalto}    publisher = {Prentice Hall}
    Should Contain    ${sisalto}    year = {2008}

Add Tag To Reference
    Add Muumiartikkeli
    Syote New    book    muumikirja    author    Jansson Tove    Muumit Kouvolassa    Otava    2006
    Syote List
    Output Should Contain    ${MUUMIARTIKKELI_LINE}
    Output Should Contain    muumikirja: Jansson Tove (2006). Muumit Kouvolassa. Otava.
    Syote Tag    muumiartikkeli    muumit
    Syote Tag    muumiartikkeli    tiede
    Syote Tag    muumikirja    muumit
    Syote List Tags
    ${odotettu}=    Catenate    SEPARATOR=\n
    ...    Citations tagged with${SPACE}${SPACE}muumit :
    ...    ${MUUMIARTIKKELI_LINE}
    ...    muumikirja: Jansson Tove (2006). Muumit Kouvolassa. Otava.
    ...    ${EMPTY}
    ...    Citations tagged with${SPACE}${SPACE}tiede :
    ...    ${MUUMIARTIKKELI_LINE}
    Output Should Contain    ${odotettu}

Help Lists Available Commands
    Syote Help
    Output Should Contain    Available commands:

Types Lists Reference Types
    Syote Types
    Output Should Contain    book
    Output Should Contain    article

Filter References By Attribute Value
    Add Clean Code Book
    Add Muumikirja
    Add Muumiartikkeli
    Syote List    type:book
    ${odotettu}=    Catenate    SEPARATOR=\n
    ...    ${MARTIN_LINE}
    ...    ${MUUMIKIRJA_LINE}
    Output Should Contain    ${odotettu}
    Syote List    type:article
    Output Should Contain    ${MUUMIARTIKKELI_LINE}
    Syote List    author:Tove
    Output Should Contain    ${MUUMIKIRJA_LINE}

Search References By Query
    Add Clean Code Book
    Add Muumikirja
    Add Muumiartikkeli
    Syote Search    Prentice
    Output Should Contain    Found 1 citation(s):
    Output Should Contain    ${MARTIN_LINE}

Search Finds Multiple References
    Add Muumikirja
    Add Muumiartikkeli
    Syote Search    Muumi
    Output Should Contain    Found 2 citation(s):
    Output Should Contain    ${MUUMIKIRJA_LINE}
    Output Should Contain    ${MUUMIARTIKKELI_LINE}

Search Without Matches
    Add Clean Code Book
    Syote Search    banaani
    Output Should Contain    No citations found containing 'banaani'.

Find Reference By DOI
    [Tags]    sprint3    network
    Syote DOI    https://doi.org/10.5334/dsj-2017-040    hienoartikkeli
    Syote List
    Output Should Contain    hienoartikkeli: ${DOI_CITATION}.

Find Reference By DOI Without Adding
    [Tags]    sprint3    network
    Syote DOI But Don't Add    10.5334/dsj-2017-040
    Output Should Contain    ${DOI_CITATION}
    Syote List
    Output Should Contain    No citations available.

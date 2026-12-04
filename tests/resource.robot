*** Settings ***
Library    ../src/ot_miniprojekti_ryhma9/AppLibrary.py

*** Keywords ***
Syote New
    [Arguments]    ${type}    ${viitekoodi}    @{kentat}
    Input    new
    Input    ${type}
    Input    ${viitekoodi}
    FOR    ${kentta}    IN    @{kentat}
        Input    ${kentta}
    END
    Run Application

Syote New Type Only
    [Arguments]    ${type}
    Input    new
    Input    ${type}
    Run Application

Syote List
    [Arguments]    ${rajaus}=${EMPTY}
    Input    list ${rajaus}
    Run Application

Syote Edit All
    [Arguments]    ${viitekoodi}    @{kentat}
    Input    edit ${viitekoodi}
    FOR    ${kentta}    IN    @{kentat}
        Input    ${kentta}
    END
    Run Application

Syote Edit Single
    [Arguments]    ${viitekoodi}    ${kentta}    ${uusiarvo}
    Input    edit ${viitekoodi} ${kentta}
    Input    ${uusiarvo}
    Run Application

Syote Delete With Ref
    [Arguments]    ${viitekoodi}
    Input    delete ${viitekoodi}
    Run Application

Syote Delete With Index
    [Arguments]    ${index}
    Input    delete
    Input    ${index}
    Run Application

Syote Help
    [Arguments]    ${kentta}=${EMPTY}
    Input    help ${kentta}
    Run Application

Syote Types
    Input    types
    Run Application

Syote Bibtex
    Input    bibtex
    Run Application

Syote Tag
    [Arguments]    ${viitekoodi}    ${tagi}
    Input    tag ${viitekoodi} ${tagi}
    Run Application

Syote List Tags
    Input    list tags
    Run Application

Syote DOI
    [Arguments]    ${doi}    ${viitekoodi}
    Input    doi ${doi}
    Input    y
    Input    ${viitekoodi}
    Run Application

Syote DOI But Don't Add
    [Arguments]    ${doi}
    Input    doi ${doi}
    Input    n
    Run Application

Syote Search
    [Arguments]    ${arvo}
    Input    search ${arvo}
    Run Application

# Valmiit viitteet testien esivalmisteluun

Add Clean Code Book
    Syote New    book    Martin09    author    Robert, Martin    Clean Code    Prentice Hall    2008

Add Muumikirja
    Syote New    book    muumikirja    author    Jansson, Tove    Muumit Kouvolassa    Ottava    2003

Add Muumiartikkeli
    Syote New    article    muumiartikkeli    Johannes Petri, Suvinen Milla    Muumien lumoisuus    Medicine & Health    2011

Syote Edit Fields
    [Documentation]    Edits only the given fields, e.g. title=New title.
    ...    Every other field prompt is answered with an empty value (keep as is).
    [Arguments]    ${viitekoodi}    &{kentat}
    FOR    ${kentta}    ${arvo}    IN    &{kentat}
        Input Edit    ${kentta}    ${arvo}
    END
    Input    edit ${viitekoodi}
    Run Application

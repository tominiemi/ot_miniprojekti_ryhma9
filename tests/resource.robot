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

Syote Find
    [Arguments]    ${doi}    ${viitekoodi}
    Input    find ${doi}
    Input    y
    Input    ${viitekoodi}
    Run Application

Syote Find But Don't Add
    [Arguments]    ${doi}
    Input    find
    Input    ${doi}
    Input    n
    Run Application
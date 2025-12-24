from backend.services.extractor import extract_degree, extract_email, extract_phone


def test_extract_email():
    text = "Veuillez contacter Jean Dupont à l'adresse jean.dupont@gmail.com."
    assert extract_email(text) == "jean.dupont@gmail.com"
    assert extract_email("Aucun email ici") == ""


def test_extract_phone_fr():
    assert extract_phone("Téléphone: 06 12 34 56 78") == "+33612345678"
    assert extract_phone("Tel: +33 (0)6 12 34 56 78") == "+33612345678"


def test_extract_phone_none():
    assert extract_phone("No phone here") == ""


def test_extract_degree_best_rank():
    text = "2018 - Master Informatique - Université de Paris\n2015 - Licence Mathématiques - Université de Lyon"
    assert extract_degree(text) == "Master Informatique"


def test_extract_degree_licence_over_bac():
    text = "Baccalauréat Scientifique 2010\nLicence Informatique 2014"
    assert extract_degree(text) == "Licence Informatique"

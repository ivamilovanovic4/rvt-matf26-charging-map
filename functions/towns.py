import unicodedata

CYRILLIC_TO_LATIN = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ђ": "dj", "е": "e", "ж": "z",
    "з": "z", "и": "i", "ј": "j", "к": "k", "л": "l", "љ": "lj", "м": "m", "н": "n",
    "њ": "nj", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "ћ": "c", "у": "u",
    "ф": "f", "х": "h", "ц": "c", "ч": "c", "џ": "dz", "ш": "s", "đ": "dj",
}

# Words OCM adds around a town name: "Novi Sad Municipality", "Градска општина Гроцка".
NOISE_WORDS = ("urban municipality", "municipality", "gradska opstina")

TOWN_ALIASES = {"belgrade": "beograd", "belgrad": "beograd"}

# Serbian postal codes 11000-11999 belong to the City of Belgrade.
BELGRADE_POSTCODE_PREFIX = "11"


def normalize_town(text):
    """'  Београд ', 'Belgrade', 'BEOGRAD' -> 'beograd'. Used both when writing and when searching."""
    # TODO: one step at a time, checking each on the towns you see in the table:
    #   1. no spaces at the ends, lower case                                  (done)
    #   2. Cyrillic to Latin (CYRILLIC_TO_LATIN)
    #   3. no diacritics: unicodedata.normalize("NFKD", text) splits "č" into "c" + a mark you can drop
    #   4. without NOISE_WORDS, single spaces
    #   5. TOWN_ALIASES

    # 2. transforming characters from cyrillic to latin:
    
    text = (text or "").strip().lower()
    
    result = ""
    for c in text:
        if c in CYRILLIC_TO_LATIN:
            result += CYRILLIC_TO_LATIN[c]
        else:
            result += c
    text = result

    # 3. removing diacritics:
    #razlaganje na karakter i marker
    text = unicodedata.normalize("NFKD", text)
    #uklanjanje markera
    result = ""
    for c in text:
        if not unicodedata.combining(c):
            result += c
    text = result

    # 4.1. removing noise words
    for word in NOISE_WORDS:
        text = text.replace(word, "")

    # 4.2. removing single spaces
    text = " ".join(text.split())

    # 5. town aliases
    text = TOWN_ALIASES.get(text, text)

    return (text or "").strip().lower()

# TESTING:
#print(normalize_town("  Београд "))
#print(normalize_town("BELGRADE"))
#print(normalize_town("Belgrad"))
#print(normalize_town("Novi Sad"))
#print(normalize_town("Čačak"))
#print(normalize_town("Šabac"))
#print(normalize_town("Novi Sad Municipality"))


def town_from_address(address):
    """The town we store for a charger: OCM's town text, normalized."""
    # TODO: many chargers have no town at all. When the text is missing, a postal code
    #       that starts with BELGRADE_POSTCODE_PREFIX still tells us it is Belgrade.
    #return normalize_town(address.get("Town"))

    # we try to get the town if it exists and return it in normalized form
    town = normalize_town(address.get("Town"))

    if town:
        return town

    # if town is missing, we check the postal code
    postcode = address.get("Postcode")

    if postcode and str(postcode).startswith(BELGRADE_POSTCODE_PREFIX):
        return "beograd"

    # if we cannot determine the town, we return emtpy string
    return ""

# TESTING:
#print(town_from_address({"Town": "Београд", "Postcode": "11000"}))
#print(town_from_address({"Town": "Novi Sad", "Postcode": "21000"}))
#print(town_from_address({"Town": "", "Postcode": "11000"}))
#print(town_from_address({"Town": "", "Postcode": "21000"}))
#print(town_from_address({"Town": None, "Postcode": None}))




import requests
import sys
from bs4 import BeautifulSoup


# make text more readable (extract unnecessary spaces)
def clean_text(s: str) -> str:
    return ' '.join(s.split()).strip()

def define_languages() -> dict:
    languages = {
        "1": "German",
        "2": "English",
        "3": "Spanish",
        "4": "French",
        "5": "Japanese",
        "6": "Dutch",
        "7": "Polish",
        "8": "Portuguese",
        "9": "Romanian",
        "10": "Russian"
    }
    return languages

# pattern for URL
def build_url(key_native: str, key_trans: str, word: str) -> str:
    languages = define_languages()
    return f"https://www.linguee.com/{languages[key_native].lower()}-{languages[key_trans].lower()}/search?source={languages[key_native].lower()}&query={word}"

# sends HTTP request to "Linguee"
def fetch_page(url: str, timeout=10):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                      'AppleWebKit/537.36 (KHTML, like Gecko) '
                      'Chrome/93.0.4577.82 Safari/537.36'
    }
    return requests.get(url, headers=headers, timeout=timeout)  # timeout - protects against waiting too long

def extract_translations(soup: BeautifulSoup):
    translations = []
    # selector to extract text
    for h3 in soup.select("h3.translation_desc"):
        trans_tag = h3.select_one("span.tag_trans a.dictLink")
        if trans_tag:
            txt = clean_text(trans_tag.get_text())
            if txt and txt not in translations:
                translations.append(txt)
    return translations

def extract_examples(soup: BeautifulSoup):
    examples = []

    for example_div in soup.select("div.example.line"):
        src = example_div.select_one("span.tag_s")
        tgt = example_div.select_one("span.tag_t")
        if src and tgt:
            s = clean_text(src.get_text())
            t = clean_text(tgt.get_text())
            if s and t:
                examples.append(s)
                examples.append(t)

    inexact = soup.select_one("div.example_lines.inexact")
    if inexact:
        for lemma in inexact.select("div.lemma"):
            lemma_tag = lemma.select_one("span.tag_lemma a.dictLink")
            trans_tag = lemma.select_one("span.tag_trans a.dictLink")
            if lemma_tag and trans_tag:
                s = clean_text(lemma_tag.get_text())
                t = clean_text(trans_tag.get_text())
                if s and t:
                    examples.append(s)
                    examples.append(t)

    return examples

def process_translation(key_native: str, key_target: str, word: str, save_to_file=False, file_handle=None):
    languages = define_languages()
    lang_name = languages[key_target]


    url = build_url(key_native, key_target, word)
    try:
        response = fetch_page(url)
    except requests.RequestException:
        print("Something wrong with your internet connection")
        return None

    if response.status_code != 200:
        print("Something wrong with your internet connection")
        return None

    soup = BeautifulSoup(response.text, 'html.parser')
    translations = extract_translations(soup)
    examples = extract_examples(soup)

    def print_both(text):
        print(text)
        if save_to_file and file_handle:
            print(text, file=file_handle)

    print_both(f"\n{lang_name} Translations:")

    found_trans = False
    if translations:
        found_trans =True
        print_both(translations[0])
    else:
        print_both("No translation found")

    print_both(f"\n{lang_name} Example:")

    if len(examples) >= 2:
        print_both(examples[0])
        print_both(examples[1])
    else:
        print_both("No example found")
    print_both("")
    return found_trans

def translate_to_all(key_native: str, word: str):
    filename = f"{word}.txt"
    found_any = False
    with open(filename, "w", encoding="utf-8") as f:
        for key in define_languages():
            if key != key_native:
                result = process_translation(key_native, key, word, True, f)
            if result:
                found_any = True
            elif result is None:
                return
    if not found_any:
        print(f"Sorry, unable to find {word}", end="")

def translate_single(key_native: str, key_target: str, word: str):
    filename = f"{word}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        result = process_translation(key_native, key_target, word, save_to_file=True, file_handle=f)
        if not result:
            print(f"Sorry, unable to find {word}", end="")


def main():

    if len(sys.argv) == 4:

        lang_native = sys.argv[1]
        lang_trans = sys.argv[2]
        word = sys.argv[3]

        l = define_languages()
        native_key = None
        trans_key = None

        for key, value in l.items():
            if value.lower() == lang_native:
                native_key = key
            elif value.lower() == lang_trans:
                trans_key = key
        if lang_trans.lower() == 'all':
            translate_to_all(native_key,word)
            return
        if native_key is None:
            print(f"Sorry, the program doesn't support {lang_native}")
            return
        if trans_key is None:
            print(f"Sorry, the program doesn't support {lang_trans}")
            return
        translate_single(native_key, trans_key, word)
        return

    print("Hello, welcome to the translator. Translator supports:")
    languages = define_languages()

    for key, value in languages.items():
        print(f"{key}. {value}")

    print("Type the number of your language:")
    lang_native = input()

    print("Type the number of a language you want to translate to or '0' to translate to all languages:")
    lang_translate = input()

    print("Type the word you want to translate:")
    word = input().strip()

    if lang_translate =='0':
        translate_to_all(lang_native, word)
    else:
        translate_single(lang_native, lang_translate, word)

if __name__ == "__main__":
    main()
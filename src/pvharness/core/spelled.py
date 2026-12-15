"""Counts written in words with the figure, as a signed delivery writes them: `dos (2) inversores` (CHG-244).

Only running text changes: tables, headings, formulas, images and code stay as they are, and a count is spelled only
before a noun of the list of its language, so values and measures are never touched. Pure functions.
"""
import re

UNITS_ES = ("cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce",
            "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno",
            "veintidós", "veintitrés", "veinticuatro", "veinticinco", "veintiséis", "veintisiete", "veintiocho",
            "veintinueve")
TENS_ES = ("", "", "", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa")
HUNDREDS_ES = ("", "ciento", "doscientos", "trescientos", "cuatrocientos", "quinientos", "seiscientos", "setecientos",
               "ochocientos", "novecientos")
UNITS_EN = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
            "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen")
TENS_EN = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")


def _es_below_thousand(n, feminine):
    if n == 100:
        return "cien"
    hundreds, rest = divmod(n, 100)
    words = []
    if hundreds:
        word = HUNDREDS_ES[hundreds]
        words.append(word[:-2] + "as" if feminine and hundreds > 1 else word)
    if rest:
        if rest < 30:
            word = UNITS_ES[rest]
        else:
            tens, unit = divmod(rest, 10)
            word = TENS_ES[tens] + (f" y {UNITS_ES[unit]}" if unit else "")
        words.append(word)
    return " ".join(words)


def _es_gender(text, feminine):
    """`uno` before a noun is `un` (masculine) or `una` (feminine), also at the end of a compound."""
    if text.endswith("veintiuno"):
        return text[:-1] + "a" if feminine else text[:-3] + "ún"
    if text == "uno" or text.endswith(" uno"):
        return text[:-3] + ("una" if feminine else "un")
    return text


def spanish(n, feminine=False):
    if n == 0:
        return "cero"
    thousands, rest = divmod(n, 1000)
    words = []
    if thousands:
        words.append("mil" if thousands == 1 else _es_gender(_es_below_thousand(thousands, feminine), feminine) + " mil")
    if rest:
        words.append(_es_gender(_es_below_thousand(rest, feminine), feminine))
    return " ".join(words)


def _en_below_thousand(n):
    hundreds, rest = divmod(n, 100)
    words = [f"{UNITS_EN[hundreds]} hundred"] if hundreds else []
    if rest:
        if rest < 20:
            words.append(UNITS_EN[rest])
        else:
            tens, unit = divmod(rest, 10)
            words.append(TENS_EN[tens] + (f"-{UNITS_EN[unit]}" if unit else ""))
    return " ".join(words) if not hundreds or not rest else f"{words[0]} and {words[1]}"


def english(n):
    if n == 0:
        return "zero"
    thousands, rest = divmod(n, 1000)
    words = [f"{_en_below_thousand(thousands)} thousand"] if thousands else []
    if rest:
        words.append(_en_below_thousand(rest))
    return " ".join(words)


def spell(n, language, feminine=False):
    return spanish(n, feminine) if language == "es" else english(n)


SKIP = re.compile(r"^\s*(\||#|!\[|\$\$|```|:::|<)")
MATH = re.compile(r"(\$[^$]*\$)")
LISTED = re.compile(r"\d\s*(,|y|e|o|u|and|or|-|–)\s*$")


def counts_in_words(text, language, nouns):
    """Every `<count> <noun>` of the running text as `<words> (<count>) <noun>`; ``nouns`` maps each noun of the
    language to its gender (`m` or `f`). Counts of 1 to 999 999 only; a count already followed by its figure, or
    written with decimals or a thousands separator, is left alone."""
    if not nouns:
        return text
    lowered = {n.lower() for n in nouns}
    names = "|".join(sorted((re.escape(n) for n in nouns), key=len, reverse=True))
    pattern = re.compile(rf"(?<![\w.,(/×x-])(\d{{1,6}})(\s+)({names})\b(?!\s*\()", re.IGNORECASE)

    def say(match):
        count, space, noun = int(match.group(1)), match.group(2), match.group(3)
        before = match.string[:match.start()]
        if not 1 <= count <= 999999 or LISTED.search(before):  # `13 y 12 módulos`: one count of a list alone reads wrong
            return match.group(0)
        if count == 1:  # a wording written for many: `1 strings` is said `un (1) string`
            noun = next((n for n in (noun[:-2], noun[:-1]) if noun.endswith("s") and n.lower() in lowered), noun)
        feminine = {n.lower(): g for n, g in nouns.items()}.get(noun.lower(), "m") == "f"
        return f"{spell(count, language, feminine)} ({count}){space}{noun}"

    lines, fenced, display = [], False, False
    for line in text.split("\n"):
        if line.strip().startswith("```"):
            fenced = not fenced
        if line.strip() == "$$" or (line.strip().startswith("$$") and not line.strip().endswith("$$")):
            display = not display
        if fenced or display or SKIP.match(line):
            lines.append(line)
            continue
        parts = MATH.split(line)
        lines.append("".join(part if part.startswith("$") else pattern.sub(say, part) for part in parts))
    return "\n".join(lines)

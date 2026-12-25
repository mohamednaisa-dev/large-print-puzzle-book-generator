"""Built-in word lists so a book can be made without supplying words.

Each entry is a word plus a short clue. Clues are original and plain.
"""

from __future__ import annotations

# theme -> language -> list of (word, clue)
THEMES: dict[str, dict[str, list[tuple[str, str]]]] = {
    "garden": {
        "en": [
            ("ROSE", "A flower that often has thorns"),
            ("SEED", "What a plant grows from"),
            ("LEAF", "A green blade on a stem"),
            ("SOIL", "Earth that plants grow in"),
            ("ROOT", "The part of a plant under the ground"),
            ("BLOOM", "To open into a flower"),
            ("HEDGE", "A row of bushes used as a fence"),
            ("WATER", "What you pour on a thirsty plant"),
            ("TULIP", "A cup-shaped spring flower"),
            ("GRASS", "The green covering of a lawn"),
            ("SPADE", "A tool for digging"),
            ("PETAL", "One piece of a flower head"),
        ],
        "es": [
            ("ROSA", "Flor que suele tener espinas"),
            ("HOJA", "Parte verde de una planta"),
            ("TIERRA", "Suelo donde crecen las plantas"),
            ("RAÍZ", "Parte de la planta bajo tierra"),
            ("FLOR", "Parte de la planta que se abre en pétalos"),
            ("RIEGO", "Acción de echar agua a las plantas"),
            ("SEMILLA", "Lo que se siembra para que nazca una planta"),
            ("JARDÍN", "Terreno con plantas y flores"),
            ("ÁRBOL", "Planta alta con tronco"),
            ("MACETA", "Recipiente para cultivar una planta"),
            ("PÉTALO", "Cada pieza de la flor"),
            ("HUERTO", "Terreno donde se cultivan verduras"),
        ],
        "de": [
            ("ROSE", "Blume, die oft Dornen hat"),
            ("BLATT", "Grüner Teil an einem Stiel"),
            ("ERDE", "Boden, in dem Pflanzen wachsen"),
            ("WURZEL", "Teil der Pflanze unter der Erde"),
            ("BLÜTE", "Geöffnete Blume"),
            ("GIESSEN", "Pflanzen Wasser geben"),
            ("SAMEN", "Woraus eine Pflanze wächst"),
            ("GARTEN", "Stück Land mit Pflanzen"),
            ("BAUM", "Große Pflanze mit Stamm"),
            ("TOPF", "Gefäß für eine Pflanze"),
            ("RASEN", "Grüne Fläche im Garten"),
            ("BEET", "Abgegrenztes Stück Gartenboden"),
        ],
        "fr": [
            ("ROSE", "Fleur qui a souvent des épines"),
            ("FEUILLE", "Partie verte d'une plante"),
            ("TERRE", "Sol où poussent les plantes"),
            ("RACINE", "Partie de la plante sous terre"),
            ("FLEUR", "Partie de la plante qui s'ouvre"),
            ("GRAINE", "Ce que l'on sème"),
            ("JARDIN", "Terrain planté de fleurs"),
            ("ARBRE", "Grande plante avec un tronc"),
            ("POT", "Récipient pour une plante"),
            ("HERBE", "Plante verte du gazon"),
            ("PÉTALE", "Chaque pièce d'une fleur"),
            ("HAIE", "Rangée d'arbustes"),
        ],
        "ja": [
            ("はな", "くさやきにさくもの"),
            ("たね", "しょくぶつがそだつもと"),
            ("はっぱ", "みどりの、きのぶぶん"),
            ("つち", "しょくぶつがねをはるところ"),
            ("みず", "しょくぶつにあげるもの"),
            ("にわ", "はなやきをうえるばしょ"),
            ("たいぼく", "みきのあるおおきなしょくぶつ"),
            ("くさ", "じめんにはえるみどり"),
            ("さくら", "はるにさくにほんの花"),
            ("はち", "しょくぶつをうえるいれもの"),
        ],
        "ar": [
            ("وردة", "زهرة لها أشواك غالباً"),
            ("بذرة", "ما تنمو منه النبتة"),
            ("ورقة", "الجزء الأخضر في النبات"),
            ("تراب", "ما تزرع فيه النباتات"),
            ("جذر", "جزء النبات تحت الأرض"),
            ("ماء", "ما تسقي به الزرع"),
            ("حديقة", "مكان فيه أشجار وأزهار"),
            ("شجرة", "نبات كبير له جذع"),
            ("عشب", "نبات أخضر قصير"),
            ("زهرة", "جزء النبات الجميل الألوان"),
            ("غصن", "فرع من الشجرة"),
            ("ثمرة", "ما تحمله الشجرة من فاكهة"),
        ],
    },
    "kitchen": {
        "en": [
            ("BREAD", "A baked loaf"),
            ("APPLE", "A round fruit, often red or green"),
            ("SPOON", "A tool for soup"),
            ("PLATE", "A dish you eat from"),
            ("OVEN", "Where bread is baked"),
            ("LEMON", "A sour yellow fruit"),
            ("HONEY", "A sweet food made by bees"),
            ("RICE", "Small grains cooked in water"),
            ("SOUP", "A hot dish eaten with a spoon"),
            ("SALT", "A seasoning from the sea or mines"),
            ("CUP", "A small vessel for a drink"),
            ("KNIFE", "A tool with a blade for cutting food"),
        ],
        "es": [
            ("PAN", "Alimento horneado de harina"),
            ("MANZANA", "Fruta redonda, roja o verde"),
            ("CUCHARA", "Cubierto para la sopa"),
            ("PLATO", "Pieza donde se sirve la comida"),
            ("HORNO", "Donde se cuece el pan"),
            ("LIMÓN", "Fruta amarilla y ácida"),
            ("MIEL", "Alimento dulce de las abejas"),
            ("ARROZ", "Grano que se cuece en agua"),
            ("SOPA", "Plato caliente que se come con cuchara"),
            ("SAL", "Condimento blanco"),
            ("TAZA", "Recipiente pequeño para beber"),
            ("CUCHILLO", "Utensilio con hoja para cortar"),
        ],
        "de": [
            ("BROT", "Gebackenes Laib"),
            ("APFEL", "Runde Frucht, oft rot oder grün"),
            ("LÖFFEL", "Besteck für die Suppe"),
            ("TELLER", "Geschirr, von dem man isst"),
            ("OFEN", "Darin wird Brot gebacken"),
            ("ZITRONE", "Saure gelbe Frucht"),
            ("HONIG", "Süßer Stoff der Bienen"),
            ("REIS", "Körner, die in Wasser garen"),
            ("SUPPE", "Warmes Gericht mit dem Löffel"),
            ("SALZ", "Weißes Gewürz"),
            ("TASSE", "Kleines Gefäß zum Trinken"),
            ("MESSER", "Werkzeug mit Klinge"),
        ],
        "fr": [
            ("PAIN", "Aliment cuit au four"),
            ("POMME", "Fruit rond, rouge ou vert"),
            ("CUILLÈRE", "Couvert pour la soupe"),
            ("ASSIETTE", "Pièce dans laquelle on mange"),
            ("FOUR", "Où l'on cuit le pain"),
            ("CITRON", "Fruit jaune et acide"),
            ("MIEL", "Aliment sucré des abeilles"),
            ("RIZ", "Grain cuit dans l'eau"),
            ("SOUPE", "Plat chaud mangé à la cuillère"),
            ("SEL", "Condiment blanc"),
            ("TASSE", "Petit récipient pour boire"),
            ("COUTEAU", "Ustensile à lame"),
        ],
        "ja": [
            ("パン", "こむぎこをやいたたべもの"),
            ("りんご", "まるいだもの"),
            ("さら", "たべものをのせるもの"),
            ("こめ", "にほんしょくのおもなしゅしょく"),
            ("しお", "あじつけにつかうもの"),
            ("みず", "のむもの"),
            ("おちゃ", "ゆでいれたのみもの"),
            ("さかな", "うみやかわでとれるたべもの"),
            ("やさい", "はたけでとれるたべもの"),
            ("はし", "たべるときに使うぼう"),
        ],
        "ar": [
            ("خبز", "طعام يخبز من الدقيق"),
            ("تفاح", "فاكهة مستديرة"),
            ("ملعقة", "أداة للحساء"),
            ("صحن", "إناء يوضع فيه الطعام"),
            ("فرن", "مكان خبز الطعام"),
            ("ليمون", "فاكهة صفراء حامضة"),
            ("عسل", "طعام حلو تصنعه النحل"),
            ("أرز", "حب يطبخ في الماء"),
            ("حساء", "طعام ساخن يؤكل بالملعقة"),
            ("ملح", "مادة بيضاء للطعام"),
            ("كوب", "إناء صغير للشرب"),
            ("سكين", "أداة حادة للقطع"),
        ],
    },
}


def theme_names() -> list[str]:
    return sorted(THEMES)


def theme_entries(theme: str, language: str) -> list[tuple[str, str]]:
    if theme not in THEMES:
        known = ", ".join(theme_names())
        raise ValueError(f"Unknown theme {theme!r}. Use one of: {known}.")
    by_lang = THEMES[theme]
    if language not in by_lang:
        raise ValueError(f"Theme {theme!r} has no {language} word list.")
    return list(by_lang[language])

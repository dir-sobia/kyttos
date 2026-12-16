#!/usr/bin/env python3
"""Writes check-data.js and media/icons/ for the "Is yours on the list?" section.

Takes the app's own list (Catalog.swift) and adds what a web visitor would type that the mock app doesn't
know yet (EXTRA) and places where the mock's answer would be too quiet (FIX, MAYBE). Run: python3 build-check.py
"""
import json, re, shutil
from pathlib import Path

HERE = Path(__file__).parent
APP = HERE.parent / "AppTemplate"
src = (APP / "Features/Onboarding/Model/Catalog.swift").read_text()
info = (APP / "Features/Result/ResultModel.swift").read_text()
flags = lambda s: re.findall(r"\.(\w+)", s)
NUTS = flags(re.search(r"nutFlags: \[Flag\] = \[(.*?)\]", src).group(1))
ANIMAL = flags(re.search(r"animal: \[Flag\] = \[(.*?)\]", src).group(1))

# ---- what people can pick ----
items = []
body = src[src.index("static let items"):src.index("static let byID")]
for kind, args in re.findall(r"\b(allergen|nut|condition|diet|avoid|pattern)\((\"(?:[^()]|\([^()]*\))*)\)", body):
    strings = re.findall(r'"([^"]*)"', args)
    bare = re.sub(r'\w+: (\[[^\]]*\]|"[^"]*")', "", args)
    watch = flags(re.sub(r'"[^"]*"', "", bare)) if kind != "condition" else flags("".join(re.findall(r"\[[^\]]*\]", bare)))
    watch = [w for w in watch if w not in ("exclusion", "dose", "load", "aiReadOnly")]
    if "nutFlags" in args: watch = NUTS
    if "animal" in bare: watch = watch + ANIMAL
    short = re.search(r'short: "([^"]+)"', args)
    terms = re.search(r"terms: \[([^\]]*)\]", args)
    rule = re.search(r"\.(exclusion|dose|load|aiReadOnly)", args)
    items.append(dict(id=strings[0], name=strings[1], short=short and short.group(1), cat={"nut": "allergen"}.get(kind, kind),
                      rule=rule and rule.group(1), watch=watch, terms=re.findall(r'"([^"]+)"', terms.group(1)) if terms else []))
assert len(items) == 108, len(items)
items += [dict(id="pregnancy", name="Pregnancy", short=None, cat="pattern", rule="life", watch=["alcohol", "caffeine"], terms=["pregnant"]),
          dict(id="breastfeeding", name="Breastfeeding", short=None, cat="pattern", rule="life", watch=["alcohol", "caffeine"], terms=["nursing"])]
by = {i["id"]: i for i in items}

# The less common allergies have no flag in the mock. Here each watches its own name.
for i in items:
    if i["cat"] == "allergen" and not i["watch"]: i["watch"] = [i["id"]]
ADD = {"ibs": ["lactose"], "fodmap": ["lactose"], "sibo": ["lactose", "polyol"], "nightshades": ["nightshade"], "migraine": ["tyramine"],
       "keto": ["carb"], "low_carb": ["carb"], "diabetes": ["sugar", "carb"], "low_sugar": ["sugar"], "low_sodium": ["sodium"],
       "cardiovascular": ["sodium", "satfat"], "natural_flavors": ["naturalFlavor"], "artificial_flavors": ["artificialFlavor"],
       "no_artificial_additives": ["color", "azo", "sweetener", "aspartame", "bha", "benzoate", "artificialFlavor", "titanium"],
       "pku": ["phe"], "alpha_gal": ["meat"], "vegan": ["poultry", "meat", "insect"], "vegetarian": ["poultry", "meat", "insect"], "jain": ["poultry", "meat", "insect", "carmine"],
       "hindu_vegetarian": ["poultry", "meat", "carmine", "insect"], "pescatarian": ["poultry", "meat"]}
for k, v in ADD.items(): by[k]["watch"] = by[k]["watch"] + v
# One ingredient can't answer these. The app reads the whole label for them.
WHOLE = ["autoimmune", "crohns", "uc", "gout", "reflux", "mcas", "pku", "organic"]

# ---- ingredients the app knows ----
about = dict(re.findall(r'"([^"]+)": "([^"]+)",', info[info.index("private static let about"):info.index("private static func nutrientAbout")]))
words = {}
for name, alias, f in re.findall(r'Term\(name: "([^"]+)"(?:, aliases: \[([^\]]*)\])?, flags: \[([^\]]*)\]\)', src):
    words[name] = dict(a=re.findall(r'"([^"]+)"', alias), f=flags(f))
# Made from several things, so a single answer could miss one.
for n in ["Pesto", "Nougat", "Praline", "Gianduja", "Worcestershire sauce", "Surimi", "Meringue", "Frangipane", "Marzipan", "Miso", "Oyster sauce", "Seitan", "Vanilla extract"]:
    words.pop(n)

EXTRA = """
Milk|skimmed milk,whole milk,milk protein|milk lactose|From cows, unless the label says otherwise.
Butter|butterfat,milk fat|milk lactose satfat|Churned cream. Only a little milk sugar is left, but it is milk.
Cream|sour cream|milk lactose satfat|The fatty part of milk.
Cheese|cheese powder|milk lactose sodium|Made from milk. Some kinds use animal rennet.
Yogurt|yoghurt|milk lactose|Milk thickened with live cultures.
Buttermilk||milk lactose|A tangy cultured milk, often used as a powder.
Lactoserum||milk lactose|The French word for whey, seen on imported packs.
Vassle|vasslepulver|milk lactose|Swedish for whey.
Hera||milk lactose|Finnish for whey.
Wheat|wheat flour,enriched flour,wheat starch,vehnäjauho,vetemjöl|gluten wheat fodmap carb|The most common source of gluten. Plain “flour” on a US label usually means this.
Einkorn||gluten wheat|An old kind of wheat. It has gluten.
Kamut|khorasan wheat|gluten wheat|A brand name for an old kind of wheat. It has gluten.
Wheat gluten|vital wheat gluten,gluten|gluten wheat|The protein from wheat, added to make bread chewy.
Seitan||gluten wheat|Cooked wheat protein, used in place of meat.
Barley|barley flour,pearl barley,malted barley|gluten fodmap|A grain with gluten. Not a kind of wheat.
Malt vinegar||gluten|Vinegar made from barley.
Egg|eggs,egg white,egg yolk,egg powder,dried egg|egg|From hens, unless the label says otherwise.
Peanut|peanuts,peanut butter,peanut flour,peanut oil|peanut|A legume, not a tree nut.
Almond|almonds,almond milk,ground almonds,almond butter|almond|A tree nut.
Cashew|cashews,cashew nuts|cashew fodmap|A tree nut.
Walnut|walnuts|walnut|A tree nut.
Hazelnut|hazelnuts,hazelnut paste,filberts|hazelnut|A tree nut.
Pistachio|pistachios|pistachio fodmap|A tree nut.
Pecan|pecans|pecan|A tree nut.
Brazil nut|brazil nuts|brazil|A tree nut.
Macadamia|macadamia nuts,macadamias|macadamia|A tree nut.
Pine nuts|pine nut,pignoli|pine|The seeds of pine trees.
Soy|soya,soybeans,soy protein,soy protein isolate,soy flour,soy milk|soy|From soybeans.
Oily fish|anchovies,anchovy,sardines,sardine,herring,mackerel|fish histamine|Small, oily fish. They go into pastes, sauces and dressings.
Liver|beef liver,pork liver,calf liver,kidney|meat|An organ meat, used in pâté and sausages.
Beer|ale,lager,stout|alcohol gluten histamine|Usually brewed from barley.
Cocoa|cocoa powder,cocoa mass,cocoa solids||Ground cocoa beans. It's what makes chocolate taste of chocolate.
Peppermint|mint,mint oil,peppermint oil,spearmint||A herb. The oil goes into sweets, gum and tea.
Phenylalanine|source of phenylalanine,contains phenylalanine|phe|Part of all protein. Labels print it as a warning when a food has aspartame.
Polysorbate 80|e433,polysorbate||An emulsifier. It keeps oil and water mixed.
Cellulose gum|carboxymethylcellulose,cmc,e466||A thickener made from plant fiber.
Fish|cod,salmon,tuna,fish oil,fish gelatin|fish|
Shrimp|prawns,prawn,shrimps|crustacean|A crustacean, which is one kind of shellfish.
Crab|crab meat|crustacean|A crustacean, which is one kind of shellfish.
Lobster||crustacean|A crustacean, which is one kind of shellfish.
Oyster|oysters,oyster sauce|mollusc|A mollusk, which is one kind of shellfish.
Sesame|sesame seeds,sesame seed|sesame|
Sesame oil|gingelly oil,til oil|sesame|Oil pressed from sesame seeds. It isn't highly refined, so it can carry sesame protein.
Halva|halvah,halwa|sesame sugar|A sweet that's often made from sesame paste.
Clams|clam,clam extract,clam juice,mussels,scallops,squid,calamari|mollusc|A mollusk, which is one kind of shellfish.
Glucosamine|glucosamine sulfate,glucosamine sulphate||A joint supplement. It's often made from shellfish shells.
Surimi|imitation crab,crab sticks,seafood sticks|fish|Minced fish shaped to look like crab.
Worcestershire sauce|worcester sauce,worcestershire|fish sodium|A savory sauce. It's usually made with anchovies.
Caesar dressing|caesar salad dressing||A creamy dressing, often made with anchovies, egg and cheese.
Fish gelatin|marine gelatin,fish gelatine|fish|Gelatin made from fish skin and bones.
Mayonnaise|mayo|egg|Egg and oil, whipped until thick.
Meringue|meringue powder|egg sugar|Whipped egg white and sugar.
Marzipan|almond paste|almond sugar|Almonds ground with sugar.
Gianduja|gianduia|hazelnut sugar|Chocolate blended with hazelnut.
Praline|pralines||A nut candy. Often pecan or hazelnut, but it can be other nuts.
Pesto|basil pesto||A basil sauce. It's often made with pine nuts or cashews, and cheese.
Almond extract|natural almond extract||A flavoring. Natural versions can come from the nut.
Mandelonas|mandelona,beer nuts,goober peas|peanut|Peanuts soaked in almond flavoring.
Miso|miso paste|soy sodium|Fermented soybean paste. Some is made with barley or rice.
Vanilla extract|vanilla||Vanilla beans soaked in alcohol.
Mustard|mustard seed,mustard seeds,mustard powder|mustard|
Celery|celery salt,celery seed|celery|
Celery powder||celery nitrite|Used in some cured meats as a natural source of nitrites.
Lupin|lupine|lupin|A legume sometimes used in flour.
Sulphur dioxide|sulfur dioxide,e220,sulfites,sulphites|sulphite|A preservative common in dried fruit and wine.
Pork|bacon,ham,pork fat|pork satfat|
Beef|beef stock,beef fat,suet|beef satfat|
Lamb|mutton|meat satfat|
Chicken|chicken stock,chicken fat,chicken powder,turkey|poultry|
Shellac|e904,confectioner's glaze|insect|A glaze made from the lac insect, used on sweets and pills.
Wine|red wine,white wine,wine vinegar|alcohol histamine tyramine sulphite|
Garlic||garlic fodmap|High in fructans, even in small amounts.
Onion|onions,shallot,shallots|onion fodmap|High in fructans, even in small amounts.
Galacto-oligosaccharides|gos,galactooligosaccharides|fodmap|A fibre made from milk sugar, added to some “digestive” foods.
Isomalt|e953|polyol fodmap|A sugar alcohol used in sugar-free sweets.
Fructose|fruit sugar|fructose fodmap sugar|The sugar found in fruit, honey and many syrups.
Apple juice concentrate|apple juice,fruit juice concentrate,pear juice concentrate|fructose fodmap sugar|Juice with the water taken out. It works like a syrup.
Corn syrup|corn syrup solids|corn sugar|A sweet syrup made from corn starch.
Corn|maize,corn starch,cornstarch,cornflour,corn flour,masa,polenta,popcorn|corn carb|
Corn oil|maize oil|corn seedOil|
Brown sugar|raw sugar,demerara sugar,muscovado|sugar|Sugar with some molasses left in, or added back.
Maple syrup||sugar|Boiled-down maple sap.
Molasses|treacle|sugar|The dark syrup left from refining sugar.
Coconut sugar||sugar coconut|Sugar from the sap of coconut palms.
Coconut|coconut milk,coconut flour,desiccated coconut|coconut|Not a tree nut.
Vegetable oil|safflower oil,rice bran oil|seedOil|
Coffee|coffee extract,green tea extract,matcha,tea extract|caffeine|
Artificial flavors|artificial flavor,artificial flavour,artificial flavours,vanillin|artificialFlavor|Flavourings made in a lab, not taken from a plant or animal.
Potato starch|potato,potato flour|nightshade carb|
Tomato|tomatoes,tomato paste,tomato powder|tomato nightshade|
Paprika|paprika extract,e160c|nightshade|
Chili|chilli,chili powder,cayenne,cayenne pepper,red pepper flakes|nightshade|
Lemon juice|lemon,orange juice,orange peel,lime juice,citrus fiber,citrus fibre,grapefruit|citrus|
Banana|banana powder|banana|
Avocado|avocado oil|avocado|
Kiwi|kiwifruit|kiwi|
Strawberry|strawberries,strawberry puree|strawberry|
Buckwheat|buckwheat flour,kasha|buckwheat carb|A seed, not a wheat. On its own it has no gluten.
Chickpea|chickpeas,chickpea flour,gram flour,besan,garbanzo beans,aquafaba|chickpea fodmap|
Lentils|lentil,lentil flour|lentils fodmap|
Pea protein|peas,pea starch,pea fibre,pea fiber|peas|
Poppy seeds|poppy seed|poppy|
Sunflower seeds|sunflower lecithin|sunflower|
Yeast|baker's yeast|yeast|
Oat milk||carb|A drink made from oats.
Rice milk||carb|A drink made from rice.
Butter beans|lima beans|fodmap|A large, flat bean. There's no butter in it.
Apple butter||sugar fodmap|Apples cooked down to a spread. There's no butter in it.
Shea butter|||A fat from the nuts of the shea tree.
Cream of tartar|||A powder left over from making wine. There's no cream in it.
Nutmeg|||A spice from a seed. Not a nut.
Xanthan gum|e415||A thickener made by fermenting sugars.
Guar gum|e412||A thickener from guar beans.
Ascorbic acid|vitamin c,e300||Vitamin C, used to keep food fresh.
Vitamin D3|cholecalciferol||Often made from lanolin, the grease in sheep's wool. It can also come from lichen.
Glycerin|glycerol,glycerine,e422||Keeps food soft. It can come from plants or animal fat.
L-cysteine|e920||A dough softener. It can be made from feathers, or by fermentation.
Rennet|animal rennet,enzymes||Used to set cheese. It can come from calves or from microbes.
Lecithin|e322||An emulsifier. It can come from soy, sunflower, rapeseed or egg.
Spices|spice,seasoning||A label doesn't always have to say which spices are in the mix.
""".strip().splitlines()
for line in EXTRA:
    name, alias, f, text = line.split("|")
    words[name] = dict(a=[x for x in alias.split(",") if x], f=f.split())
    if text: about[name.lower()] = text

def put(name, **k):
    for key, v in k.items(): words[name][key] = words[name][key] + v
words["Soy lecithin"]["a"] = ["soya lecithin"]
words["Ethanol"]["a"] = ["alcohol"]
put("Honey", f=["fodmap"])                                   # excess fructose (Monash)
put("Aged cheese", f=["lactose", "tyramine", "sodium"]); put("Salami", f=["tyramine", "sodium", "satfat"]); put("Sauerkraut", f=["tyramine", "sodium"])
put("Soy sauce", f=["tyramine", "sodium"]); put("Tamari", f=["sodium"]); put("Fish sauce", f=["sodium"]); put("Monosodium glutamate", f=["sodium"])
put("Whey protein", f=["lactose"]); put("Sea salt", f=["sodium"]); put("Baking soda", f=["sodium"])
put("High fructose corn syrup", f=["corn"]); put("Sunflower oil", f=["sunflower"]); put("Coconut oil", f=["satfat"])
put("Palm oil", f=["satfat"]); put("Palm kernel oil", f=["satfat"]); put("Lard", f=["satfat"]); put("Tallow", f=["satfat"]); put("Ghee", f=["satfat"])
put("Rice flour", f=["carb"]); put("Maltodextrin", f=["carb"]); put("Whole grain oats", f=["carb"], a=["rolled oats", "oat flour", "oatmeal"])
put("Natural flavors", f=["naturalFlavor"], a=["natural flavor", "natural flavour", "natural flavours", "natural flavouring"])
for n in ["Spelt", "Semolina", "Durum", "Farro", "Triticale", "Bulgur", "Couscous", "Rye"]: put(n, f=["carb", "fodmap"])
put("Rye", a=["rye flour"])

# A match that is only a maybe: a heads-up, with its own reason.  word -> {who: reason}
diets = ["vegan", "vegetarian", "jain", "hindu_vegetarian"]; strict = diets + ["halal", "kosher"]
grain = ["gluten", "celiac", "gluten_free", "wheat"]
each = lambda who, why: {w: why for w in who}
source = "It can come from an animal, and the pack doesn’t have to say."
cert = "It depends on how it was prepared. Look for a certificate."
MAYBE = {
    "Whole grain oats": each(grain, "Oats are often grown and milled beside wheat. Look for oats marked gluten-free."),
    "Oat milk": each(grain, "Oats are often grown and milled beside wheat. Look for oats marked gluten-free."),
    "E471": each(strict + ["pescatarian", "pork_free", "beef_free"], source), "Glycerin": each(strict, source), "L-cysteine": each(strict, source),
    "Vitamin D3": each(diets, "It’s often made from sheep’s wool. Look for “vegan D3”."),
    "Rennet": each(strict, "It can come from calves or from microbes. Ask the maker."),
    "Cheese": each(["vegetarian", "jain", "hindu_vegetarian", "halal", "kosher"], "It may be made with animal rennet."),
    "Aged cheese": each(["vegetarian", "jain", "hindu_vegetarian", "halal", "kosher"], "It may be made with animal rennet."),
    "Gelatin": each(["halal", "kosher", "pork_free", "beef_free", "pescatarian"], "It can be pork, beef or fish. Look for a stated source."),
    "Natural flavors": {**each(diets, source), **each(["ibs", "fodmap", "sibo", "garlic", "onion"], "It can include garlic or onion.")},
    "Beef": each(["halal", "kosher"], cert), "Lamb": each(["halal", "kosher"], cert), "Chicken": each(["halal", "kosher"], cert), "Tallow": each(["halal", "kosher"], cert),
    "Carmine": each(["halal", "kosher"], "Made from insects. Authorities differ, so check with yours."), "Shellac": each(["halal", "kosher"], "Made from insects. Authorities differ, so check with yours."),
    "Lactose": each(["milk"], "It’s made from milk. Even purified, it can carry traces of milk protein."),
    "Milk": each(["alpha_gal"], "Some people with alpha-gal react to dairy too."), "Cream": each(["alpha_gal"], "Some people with alpha-gal react to dairy too."),
    "Butter": each(["alpha_gal"], "Some people with alpha-gal react to dairy too."), "Cheese ": {},
    "Lecithin": each(["soy", "eggs", "sunflower", "vegan"], "It can come from soy, sunflower, rapeseed or egg."),
    "Spices": each(["nightshades", "garlic", "onion", "ibs", "fodmap", "sibo", "mustard", "celery"], "The mix isn’t always spelled out."),
    "Dextrose": each(["corn"], "It’s usually made from corn."), "Maltodextrin": each(["corn"], "It’s usually made from corn."),
    "Glucose syrup": each(["corn"], "It’s usually made from corn or wheat."), "Vegetable oil": each(["soy", "corn", "sunflower"], "The pack may not say which plant it came from."),
    "Yeast extract": {**each(["msg"], "It can contain glutamate."), **each(grain[:3], "Some is grown on barley. Look for a gluten-free mark.")},
    "Autolyzed yeast": each(["msg"], "It can contain glutamate."), "Hydrolyzed vegetable protein": {**each(["msg"], "It can contain glutamate."), **each(grain, "It can be made from wheat.")},
    "Wine": each(["halal"], "It contains alcohol."), "Citric acid": each(["citrus"], "It’s usually made by fermentation, not from fruit. Ask your doctor if you react to it."),
    "Tamari": each(grain, "Some brands include wheat."), "Pea protein": each(["peanuts"], "Peas and peanuts are related. A few people react to both."),
}
MAYBE.pop("Cheese "); MAYBE.pop("Wine")
def hint(names, who, why):
    for n in names: MAYBE[n] = {**MAYBE.get(n, {}), who: why}
# Commonly reported triggers for conditions the mock has no list for. Always a heads-up. Sources: guides/pages/*.md
hint(["Yeast extract", "Autolyzed yeast", "Oily fish", "Anchovy paste", "Liver", "Shrimp", "Crab", "Lobster", "Oyster"], "gout", "High in purines, which your body turns into uric acid.")
hint(["Beer", "Wine", "Ethanol"], "gout", "Alcohol is linked to gout attacks, beer most of all.")
hint(["High fructose corn syrup"], "gout", "Not a purine, but sugary drinks made with it are linked to gout.")
hint(["Cocoa", "Coffee", "Caffeine", "Guarana", "Peppermint", "Tomato", "Lemon juice", "Chili", "Beer", "Wine", "Ethanol"], "reflux", "Often linked to reflux. It doesn’t bother everyone.")
hint(["Beer", "Wine", "Ethanol", "Monosodium glutamate", "Shrimp", "Crab", "Lobster", "Oyster", "Tomato", "Aged cheese", "Sauerkraut"], "mcas", "People with MCAS often report it. Triggers differ a lot.")
for who in ("diabetes", "keto", "low_carb", "low_sugar"): hint(["Maltodextrin"], who, "It’s a starch, but your body turns it into glucose fast. Check the carbohydrate line.")
hint(["Lupin", "Lupin flour"], "peanuts", "Lupin is related to peanut, and some people react to both. Ask your doctor.")
hint(["Marzipan"], "peanuts", "It’s made from almond, but it can contain peanut too.")
hint(["Hydrolyzed vegetable protein"], "peanuts", "It’s sometimes made from peanut.")
for who in ("shellfish", "crustaceans", "vegan", "vegetarian", "kosher"): hint(["Glucosamine"], who, "It’s often made from shellfish shells. Look for a plant-based source.")
for who in ("shellfish", "crustaceans", "crab"): hint(["Surimi"], who, "It’s fish, but it can have real crab or crab flavoring in it.")
hint(["Surimi"], "eggs", "It can contain egg.")
for who in ("fish", "vegan", "vegetarian", "jain", "hindu_vegetarian"): hint(["Caesar dressing"], who, "It’s often made with anchovies.")
hint(["Caesar dressing"], "eggs", "It’s often made with egg.")
for who in ("milk", "dairy_free"): hint(["Caesar dressing", "Pesto"], who, "It’s often made with cheese.")
hint(["Praline"], "tree_nuts", "It’s made with nuts. Check which ones."); hint(["Pesto"], "tree_nuts", "It’s often made with pine nuts or cashews.")
for who in ("tree_nuts", "almond"): hint(["Almond extract"], who, "Natural almond extract can come from the nut. Artificial ones are generally safe.")
for who in ("gluten", "celiac", "gluten_free"): hint(["Miso"], who, "Some miso is made with barley. Look for a gluten-free mark.")
for who in ("halal", "alcohol_free"): hint(["Vanilla extract"], who, "It’s made with alcohol. Opinions differ on small amounts.")
hint(["Pesto"], "vegan", "It’s often made with cheese.")
hint(["Carmine"], "kosher", "Made from insects. Major kosher agencies don’t accept it.")
hint(["Polysorbate 80"], "vegan", "It can come from an animal, and the pack doesn’t have to say.")
about["maltodextrin"] = "A powder made from starch, usually corn. It isn't made from malt."
about.update({"arachis oil": "Another name for peanut oil. Arachis is the plant's Latin name.", "groundnut": "Another name for peanut.", "lupin flour": "Flour from lupin, a legume. Used in some gluten-free and vegan food.", "hydrolyzed vegetable protein": "A savory flavoring made by breaking down plant protein, often soy.", "walnut oil": "Oil pressed from walnuts.", "sodium caseinate": "A milk protein that keeps creamers and processed food smooth.", "calcium caseinate": "A milk protein, common in protein bars and shakes.", "casein": "The main protein in milk. It's what sets into cheese.", "ghee": "Butter cooked until the water and most milk solids are gone.", "lactalbumin": "One of the proteins in whey.", "milk solids": "What's left of milk when the water is gone.", "milk powder": "Dried milk, common in chocolate and bread.", "lactose": "The sugar in milk. It's used in seasonings, sweets and pills.", "whey protein": "The protein from whey, dried for shakes and bars.", "albumin": "The main protein in egg white.", "ovalbumin": "A protein from egg white.", "lysozyme": "An enzyme, usually from egg white, used to preserve some cheeses.", "semolina": "Coarsely ground wheat, used for pasta.", "spelt": "An old type of wheat.", "hydrolyzed wheat protein": "Wheat protein broken down to add flavor or hold moisture.", "soy sauce": "A salty sauce brewed from soybeans, usually with wheat.", "couscous": "Tiny pieces of wheat pasta.", "textured vegetable protein": "Soy flour with the oil taken out, shaped to act like ground meat.", "edamame": "Young green soybeans.", "tamari": "A soy sauce made with little or no wheat.", "tempeh": "Soybeans fermented and pressed into a block.", "tahini": "A paste of ground sesame seeds.", "gomasio": "Toasted sesame seeds ground with salt.", "benne": "An older name for sesame seed.", "fish sauce": "A salty sauce made from fermented fish.", "anchovy paste": "Ground, salted anchovies.", "shrimp paste": "Fermented, ground shrimp.", "krill oil": "Oil from krill, which are tiny crustaceans.", "lard": "Pork fat.", "aged cheese": "Cheese left to ripen for months. Some kinds use animal rennet."})
about["olive oil"] = "Oil pressed from olives."
about["pectin"] = "A fibre from fruit that sets jam. It's used in place of gelatin."
about["citric acid"] = "A sharp-tasting acid. It's found in citrus fruit, but the kind in food is usually made by fermenting sugar."
for n, m in MAYBE.items():
    assert n in words, n
    for w in m: assert w in by, w

KIND = {"phe": "phenylalanine", "milk": "milk", "lactose": "milk sugar", "gluten": "gluten", "wheat": "wheat", "egg": "egg", "peanut": "peanut", "soy": "soy", "fish": "fish", "crustacean": "shellfish", "mollusc": "shellfish",
        "sesame": "sesame", "mustard": "mustard", "celery": "celery", "lupin": "lupin", "sulphite": "sulphites", "gelatin": "animal gelatin", "carmine": "insects", "insect": "insects", "honey": "honey", "pork": "pork",
        "beef": "beef", "meat": "meat", "poultry": "poultry", "alcohol": "alcohol", "histamine": "histamine", "fodmap": "FODMAPs", "polyol": "sugar alcohols", "fructose": "fructose", "garlic": "garlic", "onion": "onion",
        "sugar": "added sugar", "carb": "starch", "sodium": "salt", "satfat": "saturated fat", "seedOil": "a seed oil", "palmOil": "palm oil", "msg": "glutamate", "carrageenan": "carrageenan", "color": "a colouring", "azo": "an azo dye",
        "titanium": "titanium dioxide", "sweetener": "an artificial sweetener", "aspartame": "aspartame", "stevia": "stevia", "nitrite": "nitrites", "benzoate": "a benzoate", "bha": "BHA or BHT", "caffeine": "caffeine",
        "coconut": "coconut", "yeast": "yeast", "nightshade": "a nightshade", "tyramine": "tyramine", "naturalFlavor": "natural flavors", "artificialFlavor": "artificial flavors", **{n: "tree nuts" for n in NUTS}}
for i in items:
    for w in i["watch"]: KIND.setdefault(w, i["name"].lower())
used = {f for w in words.values() for f in w["f"]}
for i in items:
    if i["id"] not in WHOLE and not used & set(i["watch"]): print("nothing in the demo matches", i["id"])
missing = [n for n in words if n.lower() not in about and not words[n]["f"]]
print("no text and no flag:", missing)

# Common ones first, so the short list looks like most people's kitchen.
FIRST = ["peanuts", "tree_nuts", "milk", "eggs", "gluten", "wheat", "soy", "sesame", "shellfish", "fish", "sulphites", "mustard", "corn", "celery",
         "celiac", "lactose", "ibs", "diabetes", "histamine", "migraine", "reflux", "fodmap", "cardiovascular", "gout", "crohns", "uc", "mcas", "sibo",
         "vegan", "vegetarian", "halal", "kosher", "gluten_free", "dairy_free", "keto", "pescatarian", "jain",
         "artificial_sweeteners", "msg", "seed_oils", "artificial_colors", "palm_oil", "caffeine", "low_sugar", "low_sodium", "pregnancy"]
items.sort(key=lambda i: (FIRST.index(i["id"]) if i["id"] in FIRST else 999, i["name"].lower()))

guide = {re.search(r"^id: (.*)", p.read_text(), re.M).group(1): p.stem for p in (HERE / "guides/pages").glob("*.md")}
for i in items:
    if i["id"] in guide: i["guide"] = guide[i["id"]]
icons = dict(re.findall(r'"(\w+)": "(oi\.[\w.]+)"', src))
out = HERE / "media/icons"; shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
for i in items:
    f = icons.get(i["id"]) and next(APP.glob(f"Assets.xcassets/OptionIcons/{icons[i['id']]}.imageset/*.svg"), None)
    if f: shutil.copy(f, out / f"{i['id']}.svg")
    i["icon"] = bool(f)
    for k in ("short", "terms", "rule"):
        if not i[k]: i.pop(k)
    if i["id"] in WHOLE: i["whole"] = True
data = dict(items=items, words=[dict(n=n, a=w["a"], f=sorted(set(w["f"]), key=w["f"].index), t=about.get(n.lower(), "").replace("'", "’"), m=MAYBE.get(n, {})) for n, w in words.items()], kind=KIND)
(HERE / "check-data.js").write_text("/* Written by build-check.py. Don't edit by hand. */\nwindow.DIET_DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
print(len(items), "things to pick,", len(words), "ingredients,", sum(1 + len(w["a"]) for w in words.values()), "names,", len(list(out.iterdir())), "icons")

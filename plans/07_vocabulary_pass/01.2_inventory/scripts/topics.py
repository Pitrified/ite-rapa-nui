"""Rough topic grouping of usable candidates."""
import os
import json, re, collections, sys
INV = os.environ["ITE_INVENTORY_DIR"]

CH = {1: "nature", 2: "people/family", 3: "animals/plants", 4: "body", 5: "food", 6: "house/objects",
      7: "house/objects", 8: "animals/plants", 9: "verbs of motion/action", 10: "verbs of motion/action",
      11: "other", 12: "particles/grammar", 13: "numbers/time", 14: "numbers/time",
      15: "verbs of motion/action", 16: "other", 17: "other"}

KW = [
 ("body", r"\b(head|eye|nose|ear|mouth|tongue|tooth|teeth|hand|arm|leg|foot|finger|hair|skin|bone|blood|heart|belly|stomach|breast|neck|back|face|lip|cheek|chin|tail|wing|navel|body|beard|forehead|knee|elbow|thigh|shoulder|rib|liver|kidney|lung|brain|sweat|tear|anatomy|throat|buttock|vein|nail|palm)\b"),
 ("numbers/time", r"\b(one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|number|day|night|morning|evening|year|month|week|time|moon|today|tomorrow|yesterday|dawn|noon|season|first|second|third|many|few|all|half|twice|once)\b"),
 ("animals/plants", r"\b(fish|bird|chicken|rat|dog|cat|pig|horse|cow|sheep|goat|shark|eel|octopus|squid|turtle|lobster|crab|shell|insect|fly|louse|lice|ant|worm|bee|animal|tern|whale|dolphin|tuna|tree|plant|flower|leaf|root|branch|seed|fruit|palm|grass|bush|banana|coconut|breadfruit|sugarcane|taro|yam|sweet potato|reed|bark|wood|vine|species|bamboo|fern|moss|egg|feather|beak|nest|fin|scale)\b"),
 ("nature", r"\b(sun|star|sky|rain|wind|cloud|sea|ocean|wave|water|lake|river|spring|stream|fire|smoke|ash|stone|rock|mountain|hill|volcano|crater|cave|island|land|earth|ground|sand|dust|mud|cliff|shore|beach|bay|coast|bay|cold|hot|warm|dry|wet|light|dark|shadow|thunder|storm|rainbow|lightning|west|east|north|south|reef|tide|current|world|universe|heat|sunrise|sunset|climate|milky way|pond|puddle|swamp|field|plain|forest)\b"),
 ("people/family", r"\b(father|mother|son|daughter|child|children|boy|girl|man|woman|husband|wife|brother|sister|uncle|aunt|grandfather|grandmother|grandparent|family|parent|baby|person|people|human|friend|chief|king|queen|nephew|niece|cousin|elder|old man|old woman|youth|lover|relative|kin|ancestor|spouse|widow|orphan|twin|stranger|enemy|slave|master|servant|girl|virgin|priest|lord|noble)\b"),
 ("food", r"\b(food|eat|drink|meat|salt|oil|bread|cook|oven|bake|roast|boil|hungry|thirsty|taste|sweet|sour|bitter|meal|feast|fat|grease|flour|sugar|milk|soup|wine|beer|alcohol|kava|ferment|raw|ripe|spicy|rotten)\b"),
 ("house/objects", r"\b(house|home|hut|door|roof|wall|floor|bed|mat|rope|string|cord|net|hook|knife|axe|adze|tool|basket|bag|bowl|cup|glass|pot|clothing|clothes|shirt|dress|cloth|hat|garment|belt|ring|necklace|comb|mirror|boat|canoe|paddle|ship|sail|spear|club|weapon|statue|moai|table|chair|box|book|paper|pen|money|ball|toy|drum|flute|ornament|bundle|handle|stick|pole|post|nail|needle|thread|bark cloth|tapa|road|path|fence|garden|pavement|platform)\b"),
 ("culture", r"\b(god|spirit|soul|ghost|ritual|ceremony|sacred|taboo|tapu|magic|sorcer|chant|song|sing|dance|tattoo|rongorongo|tablet|festival|myth|legend|story|tradition|belief|curse|mana|offering|burial|grave|dead|death|ahu|birdman|temple|prayer|language|word|speak|speech|say|tell|ask|call|name|talk|voice|sound|noise|laugh|cry|shout|whisper|sing|chant|recite|war|fight|battle|kill|spear|tribe|clan|law|chief)\b"),
]

def topic(c):
    pos = set(c["pos"])
    if c["source"] == "ids":
        chap = int(c["ids_matches"][0]["parameter_id"].split("-")[0])
        return CH[chap]
    if pos & {"particle", "pronoun", "preposition", "determiner", "article", "conjunction", "interjection", "adverb"}:
        return "particles/grammar"
    if "numeral" in pos:
        return "numbers/time"
    g = " ".join(c["en_glosses"]).lower()
    if "verb" in pos:
        # body-part or nature verbs stay verbs
        return "verbs of motion/action"
    # IDS chapter when matched
    if c["ids_matches"]:
        chaps = collections.Counter(int(m["parameter_id"].split("-")[0]) for m in c["ids_matches"])
        # prefer a chapter agreeing with keyword, else first
    for name, rx in KW:
        if re.search(rx, g):
            return name
    if c["ids_matches"]:
        return CH[int(c["ids_matches"][0]["parameter_id"].split("-")[0])] if int(c["ids_matches"][0]["parameter_id"].split("-")[0]) <= 17 else "other"
    if "adjective" in pos:
        return "other"
    return "other"

if __name__ == "__main__":
    c = [json.loads(l) for l in open(f"{INV}/candidates.jsonl")]
    u = [x for x in c if not x["exclude"]]
    cnt = collections.Counter()
    for x in u:
        cnt[(x["source"], topic(x))] += 1
    print(cnt)
    if len(sys.argv) > 1:
        for x in u:
            if x["source"] == "wiktionary-en" and topic(x) == sys.argv[1]:
                print(x["source_form"], x["pos"], x["en_glosses"][:2])

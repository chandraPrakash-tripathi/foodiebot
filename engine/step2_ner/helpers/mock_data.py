import json
import random
import re

# Seed for reproducibility
random.seed(42)

# --- 1. ENTITY DATABASE (Expanded for Indian Context) ---
entities_db = {

    "DISH": [
        # South Indian
        "masala dosa", "plain dosa", "rava dosa", "onion dosa", "uttapam", "idli",
        "medu vada", "sambar", "rasam", "pongal", "appam", "puttu", "pesarattu",
        "bisi bele bath", "curd rice", "tamarind rice", "lemon rice", "coconut rice",
        # North Indian
        "paneer butter masala", "dal makhani", "chole bhature", "rajma chawal",
        "aloo paratha", "gobi paratha", "paneer paratha", "methi paratha",
        "butter naan", "tandoori roti", "puri", "bhatura", "missi roti",
        "palak paneer", "matar paneer", "shahi paneer", "kadai paneer",
        "aloo gobi", "aloo matar", "baingan bharta", "dal tadka", "dal fry",
        "chana masala", "rajma masala", "sarson da saag", "makki di roti",
        # Biryani & Rice
        "chicken biryani", "mutton biryani", "veg biryani", "egg biryani",
        "hyderabadi biryani", "lucknowi biryani", "kolkata biryani", "prawn biryani",
        "jeera rice", "veg pulao", "matar pulao",
        # Street Food
        "pav bhaji", "vada pav", "dabeli", "kachori", "samosa", "aloo tikki",
        "ragda pattice", "sev puri", "bhel puri", "pani puri", "golgappa",
        "dahi puri", "papdi chaat", "aloo chaat", "chhole tikki", "kathi roll",
        "frankie", "momos", "tandoori momos", "corn chaat",
        # Non-Veg
        "butter chicken", "chicken tikka masala", "chicken tikka", "tandoori chicken",
        "chicken korma", "chicken rogan josh", "mutton rogan josh", "keema matar",
        "fish curry", "prawn masala", "egg curry", "egg bhurji", "omelette",
        "chicken 65", "chicken lollipop", "seekh kebab", "shammi kebab",
        # Chinese / Indo-Chinese
        "hakka noodles", "schezwan noodles", "veg fried rice", "egg fried rice",
        "chicken fried rice", "manchurian", "gobi manchurian", "paneer manchurian",
        "spring rolls", "hot and sour soup", "manchow soup", "sweet corn soup",
        # Snacks & Breakfast
        "poha", "upma", "sheera", "rava idli", "bread upma", "sabudana khichdi",
        "dhokla", "khandvi", "thepla", "fafda jalebi", "misal pav",
        # Desserts & Sweets
        "gulab jamun", "rasgulla", "jalebi", "halwa", "gajar ka halwa",
        "kheer", "payasam", "rabri", "kulfi", "falooda", "shrikhand",
        "modak", "ladoo", "barfi", "peda", "mysore pak", "sandesh",
        "malpua", "imarti", "ghevar", "balushahi",
        # Drinks
        "masala chai", "cutting chai", "irani chai", "kadak chai",
        "lassi", "sweet lassi", "mango lassi", "salted lassi",
        "nimbu pani", "shikanjvi", "jaljeera", "aam panna",
        "sugarcane juice", "coconut water", "chaas", "buttermilk",
        "filter coffee", "cold coffee", "badam milk", "thandai",
        # Regional specialties
        "litti chokha", "sattu paratha", "thukpa", "momos soup",
        "undhiyu", "handvo", "khaman", "patra",
        "kosha mangsho", "shorshe ilish", "chingri malai curry",
        "neer dosa", "kori rotti", "rogan josh", "dum aloo", "yakhni pulao",
    ],

    "QUANTITY": [
        # English numbers
        "1", "2", "3", "4", "5", "6", "10", "12",
        "one", "two", "three", "four", "five", "six",
        # Hindi numbers
        "ek", "do", "teen", "chaar", "paanch",
        # Portions
        "half plate", "full plate", "quarter plate",
        "half", "full", "single", "double",
        "small", "medium", "large",
        "small plate", "large plate",
        # Hindi portion terms
        "adha", "poora", "chota", "bada",
        "ek plate", "do plate", "teen plate",
        # Counts
        "2 plates", "3 plates", "4 pieces", "6 pieces",
        "ek glass", "do glass", "ek cup", "do cup",
        "ek bowl", "do bowl",
        # Casual
        "thoda", "bahut", "zyada", "kam",
        "a little", "a lot", "extra",
    ],

    "TASTE": [
        # Spice level
        "spicy", "very spicy", "extra spicy", "less spicy", "mild",
        "medium spicy", "medium", "not too spicy", "not spicy",
        # Hindi spice terms
        "tikha", "bahut tikha", "kam tikha", "thoda tikha",
        "bilkul tikha nahi", "mirchi wala", "bina mirchi",
        "zyada mirchi", "kam mirchi", "mirchi mat daalna",
        # Other taste profiles
        "sweet", "tangy", "sour", "salty", "savory",
        "meetha", "khatta", "namkeen", "chatpata",
        "crispy", "soft", "crunchy",
        # Temperature
        "hot", "cold", "warm", "garam", "thanda",
        "piping hot", "chilled",
        # Combo
        "sweet and sour", "khatta meetha", "spicy and tangy",
    ],

    "DIET": [
        # Indian dietary preferences
        "jain", "pure jain", "strict jain",
        "veg", "pure veg", "vegetarian",
        "non-veg", "eggetarian",
        "vegan",
        # Religious / community
        "no onion no garlic", "no onion", "no garlic",
        "satvik", "without onion garlic", "bina pyaaz lahsun",
        "halal", "halal only",
        # Health
        "low calorie", "low fat", "low carb", "low oil",
        "sugar free", "diabetic friendly", "diabetic",
        "gluten free", "dairy free", "lactose free",
        "high protein", "keto", "healthy",
        # Fasting
        "farali", "vrat ka", "upvas", "fasting",
        "sabudana only", "sendha namak",
    ],

    "MODIFIER": [
        # Additions
        "extra cheese", "extra butter", "extra ghee", "extra cream",
        "extra sauce", "extra gravy", "extra masala", "extra chutney",
        "extra sambar", "extra pickle", "extra papad",
        # Reductions
        "less oil", "less butter", "less ghee", "less salt",
        "less spice", "less masala", "kam tel", "kam namak",
        # Without
        "without onion", "without garlic", "bina pyaaz", "bina lahsun",
        "without coriander", "bina dhaniya", "without tomato",
        # Garnish / sides
        "pyaaz aur nimbu", "onion and lemon", "with raita",
        "with papad", "with salad", "with green chutney",
        "with tamarind chutney", "with mint chutney",
        # Bread choices
        "with naan", "with roti", "with paratha", "with rice",
        "with bread", "with pav",
        # Toppings
        "mayonnaise", "schezwan sauce", "extra sev", "sev on top",
        "cheese on top", "butter on top", "cream on top",
        # Cooking style
        "extra crispy", "well done", "lightly cooked",
        "dry", "with gravy", "semi-dry",
        # Specific Indian adds
        "tadka on top", "desi ghee", "with pickle",
        "with curd", "with dal", "loaded", "double masala",
    ],

    "PAYMENT": [
        # UPI Apps
        "GPay", "Google Pay", "PhonePe", "Paytm", "BHIM UPI",
        "Amazon Pay", "WhatsApp Pay", "CRED", "MobiKwik",
        # Generic
        "UPI", "online", "digital",
        # Traditional
        "cash", "card", "debit card", "credit card",
        "swipe", "COD", "cash on delivery",
        # Hindi
        "naqad", "online payment", "net banking",
        # Wallets
        "wallet", "Paytm wallet", "Ola Money",
    ],
}

# --- 2. TEMPLATE ARCHITECTURE ---
# Covers: ordering, customization, diet inquiry, payment, complaints,
#         reorders, quantity changes, Hinglish mix, group orders, etc.

templates = [

    # --- Basic Orders ---
    "I want {Q} {D}",
    "Give me {Q} {D}",
    "Get me {Q} {D} please",
    "I'd like to order {Q} {D}",
    "Can I get {Q} {D}?",
    "Mujhe {Q} {D} chahiye",
    "Ek {D} dena",
    "{Q} {D} dena bhai",
    "Bhai {Q} {D} laga do",
    "{Q} {D} milega kya?",

    # --- Orders with Taste ---
    "I want {Q} {T} {D}",
    "Please give me {Q} {T} {D}",
    "Order {Q} {D} and make it {T}",
    "Ek {T} {D} laga do",
    "{Q} {D} {T} banana",
    "{D} {T} chahiye",
    "Make the {D} {T} please",
    "{T} {D} dena, {Q} pieces",

    # --- Orders with Modifier ---
    "I want {Q} {D} with {M}",
    "Please get {Q} {D} with {M}",
    "Add {M} to my {D}",
    "{D} mein {M} daalna",
    "Need {Q} {D} with {M} and {M}",
    "Get me {D} with {M}",
    "{Q} {D} with {M} please",

    # --- Orders with Taste + Modifier ---
    "Please get {Q} {T} {D} with {M}",
    "I want {T} {D} with {M}",
    "{Q} {T} {D} with {M} bana do",
    "Ek {T} {D} with {M} dena",

    # --- Diet-based Queries ---
    "{DI} {D} milega kya?",
    "Do you have {DI} {D}?",
    "Is your {D} {DI}?",
    "Kya {D} {DI} hai?",
    "I need {DI} {D}",
    "Only {DI} {D} please",
    "Can I get {DI} version of {D}?",
    "{DI} option hai {D} mein?",

    # --- Diet + Quantity ---
    "Give me {Q} {DI} {D}",
    "I want {Q} {DI} {D}",
    "{Q} {DI} {D} chahiye",

    # --- Payment ---
    "Can I pay for the {D} via {P}?",
    "I'll pay by {P}",
    "Payment {P} se kar sakta hoon?",
    "Accept karte ho {P}?",
    "{P} se payment loge?",
    "Is {P} accepted here?",
    "Bill {P} mein dena",
    "I want to pay using {P} for my {D}",

    # --- Reorders ---
    "Same {D} again please",
    "Repeat my {D} order",
    "Ek aur {D} dena",
    "Wahi {D} dobara",
    "Once more {Q} {D}",
    "Phir se {Q} {D} chahiye",

    # --- Quantity Changes ---
    "Make that {Q} {D}",
    "Change to {Q} {D}",
    "{Q} {D} kar do",
    "Actually make it {Q} {D}",
    "{D} {Q} karo",

    # --- Complaints / Feedback ---
    "My {D} is too {T}, please fix it",
    "{D} bahut {T} hai, change karo",
    "The {D} is not {T} enough",
    "{D} mein {M} nahi tha",
    "Mera {D} {T} nahi tha",

    # --- Customization Heavy ---
    "{Q} {D} with {M}, {T} banana",
    "I want {T} {D} with {M} and {M}, {Q} please",
    "{Q} {DI} {D} with {M}",
    "Please make {Q} {T} {DI} {D} with {M}",
    "{DI} {D} chahiye, {T} banana aur {M} daalna",

    # --- Group / Bulk Orders ---
    "Order {Q} {D} for the table",
    "Table ke liye {Q} {D} lao",
    "{Q} {D} for {Q} people",
    "Sab ke liye {Q} {D}",

    # --- Polite / Formal ---
    "Could you please bring {Q} {D}?",
    "Would it be possible to get {Q} {T} {D}?",
    "May I have {Q} {D} with {M}?",
    "Kripya {Q} {D} dena",

    # --- Casual / Slangy ---
    "Bhai ek {D} maar do yaar",
    "Yaar {Q} {D} jaldi lao",
    "Jaldi {Q} {D} pack karo",
    "Boss {Q} {D} dena please",
    "{D} ek dum jaldi chahiye, {Q}",

    # --- Takeaway / Delivery ---
    "{Q} {D} parcel karo",
    "{Q} {D} pack kar do",
    "Parcel mein {Q} {D} dena",
    "Home delivery chahiye {Q} {D} ka",
    "{Q} {D} takeaway please",

    # --- Add-on / Side order ---
    "Also get {Q} {D}",
    "Saath mein {Q} {D} bhi dena",
    "And add {Q} {D} to the order",
    "Plus {Q} {D}",

    # --- Availability Check ---
    "Is {D} available?",
    "{D} available hai kya?",
    "Kya {D} milega aaj?",
    "{D} hai menu mein?",
    "Do you serve {D}?",

    # --- Time-based ---
    "Pack {Q} {D} for lunch",
    "Dinner ke liye {Q} {D} ready karo",
    "Breakfast mein {Q} {D} chahiye",
    "Morning {Q} {D} please",
]

label_map = {
    "{Q}": "QUANTITY", "{D}": "DISH", "{T}": "TASTE",
    "{DI}": "DIET", "{M}": "MODIFIER", "{P}": "PAYMENT"
}


def fill_template(template):
    """
    Fill placeholders in order of appearance, computing character offsets
    correctly after each substitution so all entity spans are accurate.
    Handles duplicate placeholders (e.g. two {M} in one template).
    """
    placeholders = re.findall(r'\{[A-Z]+\}', template)

    text = template
    entities = []

    for placeholder in placeholders:
        replacement = random.choice(entities_db[label_map[placeholder]])
        start = text.find(placeholder)
        text = text.replace(placeholder, replacement, 1)
        end = start + len(replacement)

        entities.append({
            "start": start,
            "end": end,
            "label": label_map[placeholder],
            "text": replacement
        })

    return text, sorted(entities, key=lambda x: x["start"])


def validate_sample(sample):
    """Assert that every stored entity span actually matches the text."""
    for ent in sample["entities"]:
        actual = sample["text"][ent["start"]:ent["end"]]
        assert actual == ent["text"], (
            f"Offset mismatch in id={sample['id']}: "
            f"expected '{ent['text']}' but got '{actual}'"
        )


def generate_ner_data(num_samples=12000):
    dataset = []

    for i in range(1, num_samples + 1):
        template = random.choice(templates)
        text, entities = fill_template(template)

        sample = {
            "id": i,
            "text": text,
            "entities": entities
        }

        validate_sample(sample)
        dataset.append(sample)

    return dataset


# --- 3. EXECUTION ---
ner_dataset = generate_ner_data(12000)

with open("indian_food_ner_data.json", "w", encoding="utf-8") as f:
    json.dump(ner_dataset, f, indent=2, ensure_ascii=False)

print(f"Generated {len(ner_dataset)} NER samples -> indian_food_ner_data.json")
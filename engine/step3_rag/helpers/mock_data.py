import json
import random

random.seed(42)

# --- MENU DATABASE (Aligned with NER dishes + intent categories) ---

menu_catalog = {
    "south_indian": [
        ("Masala Dosa", "Crispy rice crepe filled with spiced potato masala, served with sambar and coconut chutney", 80, 12, 320, ["gluten"], ["veg", "vegan"], ["crispy", "savory", "tangy"], ["rice batter", "urad dal", "potato", "onion", "mustard seeds", "curry leaves", "turmeric", "coconut chutney", "sambar"], 1),
        ("Plain Dosa", "Classic thin crispy dosa served with sambar and two chutneys", 60, 10, 250, ["gluten"], ["veg", "vegan"], ["crispy", "savory"], ["rice batter", "urad dal", "oil"], 0),
        ("Rava Dosa", "Instant semolina dosa with onions, green chilli and coriander, thin and lacy", 90, 12, 280, ["gluten"], ["veg"], ["crispy", "savory", "spicy"], ["semolina", "rice flour", "onion", "green chilli", "coriander", "cumin"], 2),
        ("Idli Sambar", "Soft steamed rice cakes served with piping hot sambar and chutneys", 60, 15, 200, [], ["veg", "vegan", "gluten_free"], ["soft", "savory", "tangy"], ["idli rice", "urad dal", "sambar", "coconut chutney", "tomato chutney"], 0),
        ("Medu Vada", "Crispy fried lentil donuts served with sambar and coconut chutney", 70, 10, 310, [], ["veg", "vegan", "gluten_free"], ["crispy", "savory", "spicy"], ["urad dal", "onion", "green chilli", "curry leaves", "ginger", "pepper"], 1),
        ("Uttapam", "Thick soft pancake topped with onions, tomatoes, green chillies and coriander", 90, 15, 340, ["gluten"], ["veg"], ["soft", "savory", "spicy"], ["rice batter", "urad dal", "onion", "tomato", "green chilli", "coriander"], 1),
        ("Pongal", "Comforting rice and lentil porridge tempered with ghee, cashews, pepper and cumin", 70, 15, 370, ["nuts"], ["veg", "gluten_free"], ["soft", "savory", "buttery"], ["rice", "moong dal", "ghee", "pepper", "cumin", "cashews", "curry leaves", "ginger"], 0),
        ("Rasam", "Thin tangy tomato and tamarind soup with pepper and spices, a South Indian staple", 40, 10, 60, [], ["veg", "vegan", "gluten_free"], ["tangy", "spicy", "savory"], ["tamarind", "tomato", "pepper", "cumin", "garlic", "mustard seeds", "curry leaves"], 2),
        ("Appam", "Soft fermented rice hoppers with crispy edges, served with coconut milk or stew", 80, 20, 220, [], ["veg", "vegan", "gluten_free"], ["soft", "sweet", "savory"], ["rice batter", "coconut milk", "yeast"], 0),
        ("Bisi Bele Bath", "Karnataka one-pot dish of rice, lentils and vegetables in aromatic spiced gravy", 120, 20, 450, ["nuts"], ["veg", "gluten_free"], ["spicy", "savory", "tangy"], ["rice", "toor dal", "vegetables", "tamarind", "bisi bele bath powder", "ghee", "cashews"], 2),
        ("Filter Coffee", "South Indian decoction coffee made with chicory, served hot in a traditional davara tumbler", 40, 5, 80, ["dairy"], ["veg"], ["bitter", "sweet", "creamy"], ["coffee decoction", "chicory", "full cream milk", "sugar"], 0),
        ("Chicken Chettinad", "Bold and fiery Chettinad chicken curry with freshly ground spices and kalpasi", 280, 25, 520, [], ["non-veg", "gluten_free"], ["very spicy", "savory", "aromatic"], ["chicken", "onion", "tomato", "chettinad masala", "coconut", "kalpasi", "marathi mokku", "curry leaves"], 4),
    ],
    "north_indian": [
        ("Paneer Butter Masala", "Cottage cheese cubes in a rich, creamy tomato-butter gravy with aromatic spices", 220, 20, 480, ["dairy"], ["veg", "jain_available"], ["creamy", "savory", "mild"], ["paneer", "tomato", "butter", "cream", "cashews", "onion", "ginger garlic paste", "kashmiri chilli"], 1),
        ("Dal Makhani", "Black lentils slow-cooked overnight with butter and cream, smoky and indulgent", 180, 30, 420, ["dairy"], ["veg", "gluten_free"], ["creamy", "savory", "smoky"], ["black urad dal", "rajma", "butter", "cream", "tomato", "ginger garlic", "spices"], 1),
        ("Chole Bhature", "Spiced chickpea curry with fluffy deep-fried bread, a Punjabi breakfast favourite", 160, 20, 650, ["gluten"], ["veg"], ["spicy", "tangy", "savory"], ["chickpeas", "maida", "onion", "tomato", "chole masala", "pomegranate powder", "ginger", "coriander"], 2),
        ("Rajma Chawal", "Red kidney beans in thick onion-tomato gravy served with steamed rice, homestyle comfort food", 150, 25, 490, [], ["veg", "gluten_free"], ["savory", "tangy", "spicy"], ["rajma", "rice", "onion", "tomato", "ginger garlic", "rajma masala", "bay leaf"], 1),
        ("Aloo Paratha", "Whole wheat flatbread stuffed with spiced mashed potato, served with butter and pickle", 80, 15, 340, ["gluten", "dairy"], ["veg"], ["savory", "spicy", "buttery"], ["whole wheat flour", "potato", "onion", "green chilli", "coriander", "ajwain", "butter", "pickle"], 1),
        ("Butter Chicken", "Tender tandoori chicken in silky tomato-butter gravy, mild and rich", 280, 20, 540, ["dairy"], ["non-veg"], ["creamy", "mild", "savory"], ["chicken", "tomato puree", "butter", "cream", "kashmiri chilli", "fenugreek leaves", "ginger garlic"], 1),
        ("Palak Paneer", "Fresh cottage cheese in smooth spinach gravy with mild spices", 200, 18, 380, ["dairy"], ["veg", "gluten_free"], ["savory", "mild", "creamy"], ["paneer", "spinach", "onion", "tomato", "cream", "garam masala", "ginger garlic"], 1),
        ("Dal Tadka", "Yellow lentils tempered with ghee, cumin, garlic and dried red chillies", 130, 15, 310, ["dairy"], ["veg", "gluten_free"], ["savory", "smoky", "spicy"], ["toor dal", "ghee", "cumin", "garlic", "dried red chilli", "tomato", "turmeric"], 1),
        ("Shahi Paneer", "Royal mughlai paneer in rich cream, saffron and nut-based gravy", 260, 20, 560, ["dairy", "nuts"], ["veg", "gluten_free"], ["creamy", "sweet", "savory", "aromatic"], ["paneer", "cream", "cashews", "saffron", "onion", "cardamom", "rose water"], 0),
        ("Sarson Da Saag", "Punjabi mustard greens slow-cooked with spices, served with makki di roti and white butter", 150, 40, 310, ["dairy"], ["veg", "gluten_free"], ["savory", "bitter", "spicy"], ["mustard leaves", "spinach", "bathua", "onion", "ginger", "garlic", "makki atta", "white butter"], 1),
        ("Baingan Bharta", "Charcoal-roasted eggplant mashed and cooked with onions, tomatoes and spices", 140, 20, 220, [], ["veg", "vegan", "gluten_free"], ["smoky", "savory", "spicy"], ["eggplant", "onion", "tomato", "green chilli", "garlic", "coriander", "mustard oil"], 1),
        ("Rogan Josh", "Kashmiri slow-cooked lamb in bold, aromatic red gravy with whole spices", 320, 40, 580, [], ["non-veg", "gluten_free"], ["spicy", "aromatic", "savory"], ["mutton", "kashmiri chilli", "yogurt", "onion", "whole spices", "fennel powder", "dry ginger"], 3),
    ],
    "street_food": [
        ("Pani Puri", "Crispy semolina puris filled with spiced potato and tangy tamarind-mint water, 6 pieces", 50, 5, 180, ["gluten"], ["veg", "vegan"], ["tangy", "spicy", "crunchy"], ["semolina puris", "potato", "chickpeas", "tamarind water", "mint water", "black salt", "cumin"], 3),
        ("Pav Bhaji", "Spiced vegetable mash cooked on tawa with butter, served with soft toasted pav buns", 100, 15, 420, ["gluten", "dairy"], ["veg"], ["spicy", "savory", "buttery"], ["mixed vegetables", "pav bhaji masala", "butter", "pav", "onion", "lemon", "coriander"], 2),
        ("Vada Pav", "Mumbai's favourite street burger - spiced potato vada in a pav with green and tamarind chutney", 30, 8, 290, ["gluten"], ["veg", "vegan"], ["spicy", "savory", "crispy"], ["potato", "besan", "pav", "green chutney", "dry garlic chutney", "tamarind chutney"], 2),
        ("Samosa", "Crispy fried pastry filled with spiced potatoes and peas, 2 pieces with chutney", 40, 10, 260, ["gluten"], ["veg", "vegan"], ["crispy", "spicy", "savory"], ["maida", "potato", "peas", "cumin", "coriander", "green chilli", "garam masala"], 2),
        ("Bhel Puri", "Light puffed rice snack tossed with chutneys, onions, tomatoes and sev", 60, 5, 210, ["gluten"], ["veg", "vegan"], ["tangy", "crunchy", "chatpata"], ["puffed rice", "sev", "onion", "tomato", "tamarind chutney", "green chutney", "chaat masala"], 1),
        ("Aloo Tikki", "Crispy shallow-fried potato patties with spices, served with chutneys and yogurt", 70, 10, 310, ["dairy"], ["veg"], ["crispy", "spicy", "savory"], ["potato", "peas", "cumin", "coriander", "green chilli", "yogurt", "chutney"], 1),
        ("Papdi Chaat", "Crispy papdi wafers layered with yogurt, chutneys, potato, chickpeas and sev", 90, 8, 350, ["gluten", "dairy"], ["veg"], ["tangy", "sweet", "spicy", "crunchy"], ["papdi", "yogurt", "tamarind chutney", "green chutney", "potato", "chickpeas", "sev", "chaat masala"], 2),
        ("Kathi Roll", "Paratha roll stuffed with paneer or chicken tikka, onions and green chutney", 130, 12, 480, ["gluten", "dairy"], ["veg"], ["spicy", "savory", "tangy"], ["paratha", "paneer tikka", "onion", "green chutney", "chaat masala", "lemon"], 2),
        ("Momos", "Steamed Tibetan-style dumplings filled with veg or chicken, with spicy chilli dip, 8 pieces", 100, 15, 320, ["gluten"], ["veg"], ["savory", "spicy"], ["maida", "cabbage", "carrot", "onion", "ginger garlic", "soy sauce", "chilli dip"], 1),
        ("Dabeli", "Kutchi street snack - spiced potato filling in a pav with pomegranate, sev and chutneys", 60, 8, 290, ["gluten", "nuts"], ["veg"], ["sweet", "spicy", "tangy", "crunchy"], ["pav", "potato", "dabeli masala", "pomegranate", "peanuts", "sev", "tamarind chutney", "date chutney"], 1),
        ("Misal Pav", "Maharashtrian sprouted moth bean curry with farsan, onion and lemon, served with pav", 100, 15, 430, ["gluten"], ["veg", "vegan"], ["spicy", "tangy", "savory"], ["moth beans", "kolhapuri masala", "farsan", "onion", "lemon", "pav", "coriander"], 3),
    ],
    "biryani_rice": [
        ("Hyderabadi Chicken Biryani", "Authentic dum biryani with basmati rice, tender chicken and aromatic saffron, cooked in sealed handi", 280, 40, 680, ["dairy"], ["non-veg", "gluten_free"], ["aromatic", "spicy", "savory"], ["basmati rice", "chicken", "saffron", "onion", "yogurt", "biryani masala", "mint", "ghee", "rose water"], 3),
        ("Veg Biryani", "Fragrant basmati rice cooked with seasonal vegetables and whole spices", 180, 30, 480, ["dairy"], ["veg", "gluten_free"], ["aromatic", "savory", "mild"], ["basmati rice", "mixed vegetables", "saffron", "onion", "yogurt", "biryani masala", "mint", "ghee"], 1),
        ("Mutton Biryani", "Slow-cooked tender mutton with long-grain basmati rice and caramelised onions", 340, 50, 780, ["dairy"], ["non-veg", "gluten_free"], ["aromatic", "spicy", "savory"], ["basmati rice", "mutton", "onion", "yogurt", "whole spices", "saffron", "mint", "ghee"], 3),
        ("Egg Biryani", "Boiled eggs layered with spiced rice and fried onions", 160, 25, 490, ["eggs", "dairy"], ["eggetarian", "gluten_free"], ["savory", "spicy", "aromatic"], ["basmati rice", "eggs", "onion", "tomato", "biryani masala", "mint", "ghee"], 2),
        ("Kolkata Biryani", "Light and fragrant biryani with potato and egg, flavoured with kewra and mace", 260, 35, 610, ["eggs", "dairy"], ["non-veg", "gluten_free"], ["aromatic", "mild", "savory"], ["basmati rice", "chicken", "potato", "egg", "kewra", "mace", "onion", "saffron"], 1),
        ("Jeera Rice", "Fragrant basmati rice tempered with cumin seeds and ghee", 100, 10, 310, ["dairy"], ["veg", "gluten_free"], ["savory", "aromatic", "buttery"], ["basmati rice", "ghee", "cumin seeds", "bay leaf", "salt"], 0),
        ("Veg Pulao", "Mildly spiced one-pot rice with mixed vegetables and whole spices", 130, 15, 370, ["dairy"], ["veg", "gluten_free"], ["savory", "mild", "aromatic"], ["basmati rice", "mixed vegetables", "whole spices", "ghee", "onion"], 0),
        ("Curd Rice", "South Indian comfort dish of soft mashed rice with yogurt, tempered with mustard and curry leaves", 80, 10, 290, ["dairy"], ["veg", "gluten_free"], ["creamy", "tangy", "mild"], ["rice", "curd", "milk", "mustard seeds", "curry leaves", "green chilli", "ginger", "pomegranate"], 0),
    ],
    "tandoor_kebabs": [
        ("Chicken Tikka", "Boneless chicken chunks marinated in yogurt and spices, chargrilled in tandoor, 6 pieces", 260, 20, 320, ["dairy"], ["non-veg", "gluten_free"], ["smoky", "spicy", "savory"], ["chicken breast", "yogurt", "tikka masala", "ginger garlic paste", "lemon", "kashmiri chilli", "mustard oil"], 2),
        ("Seekh Kebab", "Minced mutton mixed with spices and herbs, skewered and grilled in tandoor, 4 pieces", 280, 20, 380, [], ["non-veg", "gluten_free"], ["smoky", "spicy", "savory"], ["mutton mince", "onion", "green chilli", "coriander", "garam masala", "raw papaya", "charcoal"], 2),
        ("Paneer Tikka", "Cottage cheese cubes marinated in tandoori masala and grilled with capsicum and onion", 220, 18, 340, ["dairy"], ["veg", "gluten_free"], ["smoky", "spicy", "savory"], ["paneer", "capsicum", "onion", "yogurt", "tikka masala", "ginger garlic", "kashmiri chilli"], 2),
        ("Tandoori Chicken", "Half chicken marinated overnight in yogurt and spices, slow-grilled in clay oven", 360, 35, 480, ["dairy"], ["non-veg", "gluten_free"], ["smoky", "spicy", "savory"], ["chicken", "yogurt", "tandoori masala", "lemon", "ginger garlic", "kashmiri chilli", "mustard oil"], 3),
        ("Malai Tikka", "Creamy white marinated chicken tikka with mild spices and cream cheese, 6 pieces", 300, 18, 410, ["dairy"], ["non-veg", "gluten_free"], ["creamy", "mild", "savory"], ["chicken", "cream cheese", "cream", "ginger garlic", "cardamom", "white pepper", "cashew paste"], 1),
        ("Hara Bhara Kabab", "Shallow-fried patties of spinach, peas and paneer with mint, 4 pieces", 160, 15, 240, ["dairy"], ["veg"], ["savory", "mild", "crispy"], ["spinach", "peas", "paneer", "green chilli", "ginger", "breadcrumbs", "mint chutney"], 1),
        ("Fish Amritsari", "Crispy batter-fried fish with ajwain and chilli, Amritsari style, 4 pieces", 280, 15, 360, ["gluten", "eggs"], ["non-veg"], ["crispy", "spicy", "savory"], ["fish fillet", "besan", "ajwain", "chilli", "ginger garlic", "lemon", "chaat masala"], 2),
        ("Chicken 65", "Deep-fried spicy chicken snack from Chennai, tossed with curry leaves, 6 pieces", 220, 15, 380, ["eggs"], ["non-veg", "gluten_free"], ["very spicy", "crispy", "savory", "tangy"], ["chicken", "red chilli", "yogurt", "ginger garlic", "curry leaves", "rice flour", "food colour"], 4),
    ],
    "indo_chinese": [
        ("Hakka Noodles", "Stir-fried noodles with vegetables and Indo-Chinese sauces, a street favourite", 140, 12, 420, ["gluten", "eggs"], ["veg"], ["savory", "spicy", "tangy"], ["hakka noodles", "cabbage", "carrot", "capsicum", "spring onion", "soy sauce", "chilli sauce", "vinegar"], 2),
        ("Veg Manchurian", "Crispy vegetable balls in tangy spicy Manchurian gravy", 160, 15, 380, ["gluten", "eggs"], ["veg"], ["spicy", "tangy", "savory"], ["cabbage", "carrot", "beans", "maida", "soy sauce", "chilli sauce", "ginger garlic", "spring onion"], 2),
        ("Chilli Chicken", "Crispy chicken tossed in spicy Indo-Chinese sauce with onions and capsicum", 220, 15, 410, ["gluten", "eggs"], ["non-veg"], ["very spicy", "savory", "tangy"], ["chicken", "capsicum", "onion", "soy sauce", "chilli sauce", "ginger garlic", "vinegar", "cornflour"], 3),
        ("Schezwan Fried Rice", "Wok-tossed rice with vegetables and fiery schezwan sauce", 160, 12, 440, ["gluten", "eggs"], ["veg"], ["very spicy", "savory", "smoky"], ["rice", "schezwan sauce", "vegetables", "spring onion", "soy sauce", "vinegar", "garlic"], 3),
        ("Chicken Fried Rice", "Classic wok-fried rice with eggs, chicken and vegetables in light sauces", 180, 12, 480, ["gluten", "eggs"], ["non-veg"], ["savory", "mild", "smoky"], ["rice", "chicken", "eggs", "carrot", "beans", "spring onion", "soy sauce", "white pepper"], 1),
        ("Honey Chilli Potato", "Crispy potato fingers tossed in sweet and spicy honey chilli sauce with sesame", 140, 12, 390, ["gluten", "eggs"], ["veg"], ["sweet", "spicy", "crispy"], ["potato", "cornflour", "honey", "chilli sauce", "sesame", "spring onion", "garlic"], 2),
        ("Manchow Soup", "Thick Indo-Chinese soup with vegetables, crispy noodles and soy sauce", 100, 10, 180, ["gluten"], ["veg"], ["savory", "spicy", "tangy"], ["vegetables", "tofu", "noodles", "soy sauce", "chilli sauce", "spring onion", "cornflour"], 2),
        ("Spring Rolls", "Crispy golden rolls filled with vegetables and glass noodles, 4 pieces", 120, 12, 280, ["gluten"], ["veg", "vegan"], ["crispy", "savory", "mild"], ["maida", "cabbage", "carrot", "glass noodles", "soy sauce", "ginger garlic", "spring onion"], 1),
    ],
    "desserts": [
        ("Gulab Jamun", "Soft milk-solid dumplings soaked in rose-saffron sugar syrup, 4 pieces", 80, 20, 320, ["dairy", "gluten"], ["veg"], ["sweet", "soft", "aromatic"], ["khoya", "maida", "sugar syrup", "rose water", "saffron", "cardamom"], 0),
        ("Rasmalai", "Soft chenna patties soaked in sweetened saffron-cardamom milk, 3 pieces", 90, 30, 280, ["dairy"], ["veg", "gluten_free"], ["sweet", "creamy", "aromatic"], ["chenna", "sugar syrup", "milk", "saffron", "cardamom", "pistachios", "rose water"], 0),
        ("Gajar Ka Halwa", "Slow-cooked grated carrot dessert with milk, ghee, sugar and dry fruits", 110, 35, 380, ["dairy", "nuts"], ["veg", "gluten_free"], ["sweet", "creamy", "aromatic"], ["grated carrot", "full cream milk", "ghee", "sugar", "cardamom", "cashews", "raisins", "almonds"], 0),
        ("Jalebi", "Crispy batter spirals deep-fried and soaked in warm sugar syrup, 6 pieces", 60, 15, 290, ["gluten"], ["veg"], ["sweet", "crispy", "tangy"], ["maida", "curd", "sugar syrup", "saffron", "food colour"], 0),
        ("Kulfi", "Traditional Indian ice cream with dense texture, malai or pistachio flavour, 2 sticks", 70, 0, 220, ["dairy", "nuts"], ["veg", "gluten_free"], ["sweet", "creamy", "aromatic"], ["full cream milk", "sugar", "cardamom", "pistachio", "saffron", "rose water"], 0),
        ("Kheer", "Creamy rice pudding slow-cooked with milk, sugar and cardamom, garnished with dry fruits", 90, 40, 310, ["dairy", "nuts"], ["veg", "gluten_free"], ["sweet", "creamy", "aromatic"], ["rice", "full cream milk", "sugar", "cardamom", "saffron", "cashews", "raisins", "almonds"], 0),
        ("Shrikhand", "Thick strained yogurt dessert sweetened with sugar and flavoured with saffron and cardamom", 80, 5, 270, ["dairy"], ["veg", "gluten_free"], ["sweet", "creamy", "tangy"], ["hung curd", "sugar", "saffron", "cardamom", "pistachios", "almonds"], 0),
        ("Falooda", "Cooling dessert drink with rose syrup, basil seeds, vermicelli, milk and kulfi", 130, 10, 380, ["dairy", "gluten", "nuts"], ["veg"], ["sweet", "creamy", "aromatic"], ["rose syrup", "basil seeds", "vermicelli", "full cream milk", "kulfi", "tutti frutti", "ice cream"], 0),
    ],
    "beverages": [
        ("Mango Lassi", "Chilled yogurt-based drink blended with Alphonso mango pulp and cardamom", 90, 5, 220, ["dairy"], ["veg", "gluten_free"], ["sweet", "creamy", "fruity"], ["yogurt", "mango pulp", "sugar", "cardamom", "milk", "ice"], 0),
        ("Masala Chai", "Spiced Indian tea brewed with ginger, cardamom, cinnamon and full cream milk", 30, 8, 90, ["dairy"], ["veg", "gluten_free"], ["spicy", "sweet", "aromatic"], ["tea leaves", "milk", "ginger", "cardamom", "cinnamon", "cloves", "sugar"], 1),
        ("Cutting Chai", "Half-glass strong Mumbai-style tea with extra ginger and minimal sugar", 20, 5, 50, ["dairy"], ["veg", "gluten_free"], ["bitter", "spicy", "strong"], ["tea leaves", "milk", "ginger", "sugar"], 1),
        ("Sweet Lassi", "Thick chilled yogurt drink sweetened with sugar and flavoured with cardamom", 70, 5, 200, ["dairy"], ["veg", "gluten_free"], ["sweet", "creamy", "chilled"], ["yogurt", "sugar", "cardamom", "milk", "cream", "ice"], 0),
        ("Salted Lassi", "Refreshing yogurt drink with black salt, roasted cumin and mint", 60, 5, 140, ["dairy"], ["veg", "gluten_free"], ["salty", "tangy", "savory"], ["yogurt", "black salt", "roasted cumin", "mint", "water", "ice"], 0),
        ("Nimbu Pani", "Fresh lime juice with black salt, roasted cumin and mint, served chilled", 30, 3, 60, [], ["veg", "vegan", "gluten_free"], ["tangy", "salty", "refreshing"], ["lemon juice", "black salt", "sugar", "roasted cumin", "mint", "water", "ice"], 0),
        ("Aam Panna", "Raw mango cooler with mint, roasted cumin and black salt, a summer classic", 50, 5, 80, [], ["veg", "vegan", "gluten_free"], ["tangy", "sweet", "refreshing"], ["raw mango", "sugar", "black salt", "roasted cumin", "mint", "ice"], 0),
        ("Thandai", "Chilled milk drink with almonds, fennel, rose petals and cooling spices", 90, 5, 250, ["dairy", "nuts"], ["veg", "gluten_free"], ["sweet", "creamy", "aromatic"], ["milk", "almonds", "fennel", "rose petals", "melon seeds", "black pepper", "saffron", "sugar"], 0),
        ("Jaljeera", "Tangy cumin-mint digestive drink with black salt and tamarind", 30, 3, 40, [], ["veg", "vegan", "gluten_free"], ["tangy", "spicy", "refreshing"], ["cumin", "mint", "tamarind", "black salt", "lemon", "coriander", "water", "ice"], 1),
        ("Chaas", "Thin spiced buttermilk with roasted cumin, curry leaves and green chilli", 30, 3, 50, ["dairy"], ["veg", "gluten_free"], ["tangy", "savory", "mild"], ["curd", "water", "roasted cumin", "curry leaves", "green chilli", "coriander", "black salt"], 0),
    ],
    "jain_special": [
        ("Jain Pav Bhaji", "Pav bhaji prepared without onion, garlic, and root vegetables, Jain certified", 110, 15, 380, ["gluten", "dairy"], ["veg", "jain"], ["spicy", "savory", "buttery"], ["tomato", "capsicum", "green peas", "pav bhaji masala", "butter", "pav", "lemon", "coriander"], 2),
        ("Jain Dal Tadka", "Yellow lentils tempered without onion and garlic, with cumin and hing", 130, 15, 290, ["dairy"], ["veg", "jain", "gluten_free"], ["savory", "mild", "smoky"], ["toor dal", "ghee", "cumin", "hing", "turmeric", "dried red chilli", "tomato"], 1),
        ("Jain Paneer Tikka", "Marinated paneer grilled with capsicum, without onion or garlic", 220, 18, 310, ["dairy"], ["veg", "jain", "gluten_free"], ["smoky", "spicy", "savory"], ["paneer", "capsicum", "yogurt", "tikka masala", "turmeric", "kashmiri chilli"], 2),
        ("Jain Kachori", "Crispy puri stuffed with spiced lentil filling, without onion garlic", 80, 15, 310, ["gluten"], ["veg", "jain", "vegan"], ["crispy", "spicy", "savory"], ["maida", "urad dal", "fennel", "coriander seeds", "dry ginger", "hing"], 1),
    ],
    "breakfast": [
        ("Poha", "Flattened rice cooked with mustard, curry leaves, onion, turmeric and lemon, light and filling", 70, 10, 260, [], ["veg", "vegan", "gluten_free"], ["savory", "tangy", "mild"], ["flattened rice", "onion", "mustard seeds", "curry leaves", "turmeric", "lemon", "coriander", "peanuts"], 0),
        ("Sabudana Khichdi", "Fasting-friendly tapioca pearls with peanuts, green chilli and cumin, popular during Navratri", 90, 15, 340, ["nuts"], ["veg", "vegan", "gluten_free", "vrat"], ["savory", "mild", "crispy"], ["sabudana", "peanuts", "green chilli", "cumin", "sendha namak", "coriander", "lemon"], 1),
        ("Bread Omelette", "Fluffy eggs with onion, tomato and green chilli, served with buttered bread slices", 80, 10, 380, ["eggs", "gluten", "dairy"], ["eggetarian"], ["savory", "spicy", "soft"], ["eggs", "onion", "tomato", "green chilli", "coriander", "butter", "bread", "pepper"], 2),
        ("Aloo Paratha with Dahi", "Whole wheat paratha stuffed with spiced potato served with fresh yogurt and pickle", 90, 15, 420, ["gluten", "dairy"], ["veg"], ["savory", "spicy", "creamy"], ["whole wheat flour", "potato", "curd", "butter", "pickle", "onion", "green chilli"], 1),
        ("Upma", "Roasted semolina porridge cooked with vegetables, mustard and curry leaves", 70, 12, 280, ["gluten"], ["veg", "vegan"], ["savory", "mild", "soft"], ["semolina", "onion", "mustard seeds", "curry leaves", "green chilli", "ginger", "vegetables", "oil"], 0),
        ("Rava Idli", "Quick semolina idli with curd and eno, topped with cashews and mustard tadka", 80, 15, 240, ["gluten", "dairy", "nuts"], ["veg"], ["savory", "soft", "mild"], ["semolina", "curd", "eno", "cashews", "mustard seeds", "curry leaves", "carrot", "coriander"], 0),
    ],
}

# Flatten all items for easy generation
all_menu_items = []
for category, items in menu_catalog.items():
    for item in items:
        all_menu_items.append((category, item))


def generate_menu_items(num_items=None):
    dataset = []
    item_counter = 1
    rest_ids = [f"rest_{str(i).zfill(3)}" for i in range(1, 11)]  # 10 mock restaurants

    items_to_use = all_menu_items if num_items is None else random.choices(all_menu_items, k=num_items)

    for category, item_data in items_to_use:
        (name, description, price_inr, prep_time, calories,
         allergens, dietary_tags, taste_profile, ingredients, spice_level) = item_data

        # Small price variation per restaurant (±10%)
        price_variation = round(price_inr * random.uniform(0.9, 1.1) / 5) * 5
        price_inr_final = max(20, price_variation)

        # Availability: 90% available
        available = random.random() > 0.1

        # Popular rank: random 1–20, lower = more popular
        popular_rank = random.randint(1, 20)

        item_id = f"item_{str(item_counter).zfill(4)}"
        rest_id = random.choice(rest_ids)

        slug_name = name.lower().replace(" ", "-").replace("'", "").replace(",", "")

        dataset.append({
            "item_id": item_id,
            "restaurant_id": rest_id,
            "name": name,
            "description": description,
            "category": category,
            "cuisine": get_cuisine(category),
            "price_inr": price_inr_final,
            "prep_time_minutes": prep_time,
            "calories": calories,
            "allergens": allergens,
            "dietary_tags": dietary_tags,
            "taste_profile": taste_profile,
            "ingredients": ingredients,
            "spice_level": spice_level,  # 0=none, 1=mild, 2=medium, 3=hot, 4=extra hot
            "available": available,
            "popular_rank": popular_rank,
            "image_url": f"https://example.com/images/{slug_name}.jpg"
        })
        item_counter += 1

    return dataset


def get_cuisine(category):
    mapping = {
        "south_indian": "South Indian",
        "north_indian": "North Indian",
        "street_food": "Indian Street Food",
        "biryani_rice": "Biryani & Rice",
        "tandoor_kebabs": "Tandoor & Kebabs",
        "indo_chinese": "Indo-Chinese",
        "desserts": "Indian Sweets & Desserts",
        "beverages": "Indian Beverages",
        "jain_special": "Jain",
        "breakfast": "Indian Breakfast",
    }
    return mapping.get(category, "Indian")


# --- GENERATE ---
menu_items = generate_menu_items()

with open("menu_items.json", "w", encoding="utf-8") as f:
    json.dump(menu_items, f, indent=2, ensure_ascii=False)

print(f"Generated {len(menu_items)} menu items -> menu_items.json")

# Summary
from collections import Counter
cats = Counter(item["category"] for item in menu_items)
print("\nBreakdown by category:")
for cat, count in sorted(cats.items()):
    print(f"  {cat}: {count} items")
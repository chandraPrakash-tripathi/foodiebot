import json
import random

# --- 1. HYPER-LOCAL INDIAN FOOD CATEGORIES ---
menu = {
    "south_indian": ["idli", "medu vada", "masala dosa", "appam", "paniyaram", "bisi bele bath", "upma", "rasam", "parotta", "chicken chettinad", "meen moilee"],
    "north_indian": ["paneer tikka masala", "dal makhani", "chole bhature", "rajma chawal", "shahi paneer", "butter chicken", "rogan josh", "sarson ka saag", "missi roti"],
    "indo_chinese": ["veg manchurian", "hakka noodles", "chilli chicken", "schezwan rice", "honey chilli potato", "veg momos", "chicken lollypop"],
    "street_food": ["pani puri", "pav bhaji", "vada pav", "samosa chaat", "bhel puri", "dahi puri", "aloo tikki", "kachori", "misal pav"],
    "biryani_rice": ["hyderabadi biryani", "lucknowi biryani", "kolkata biryani", "jeera rice", "veg pulao", "egg biryani", "curd rice", "lemon rice"],
    "tandoor_kebabs": ["chicken tikka", "seekh kebab", "paneer tikka", "tandoori chicken", "malai tikka", "hara bhara kabab", "fish amritsari"],
    "breads": ["butter naan", "garlic naan", "tandoori roti", "lachha paratha", "rumali roti", "kulcha", "thepla"],
    "desserts": ["gulab jamun", "rasmalai", "gajar ka halwa", "jalebi", "kulfi", "mishti doi", "shrikhand", "payasam", "ghevar"],
    "beverages": ["mango lassi", "masala chai", "filter coffee", "chaas", "shikanji", "jaljeera", "thums up", "limca", "kokum sharbat", "badam milk"],
    "jain_special": ["jain pav bhaji", "jain paneer tikka", "jain dal tadka", "jain kachori", "banana chips", "jain pizza"],
    "breakfast": ["poha", "sabudana khichdi", "bread omelette", "paratha with dahi", "puri bhaji"],
    "fast_food": ["veg burger", "paneer wrap", "chicken sandwich", "peri peri fries", "margherita pizza"]
}

all_items = [item for sublist in menu.values() for item in sublist]

# --- 2. THE INTENT ARCHITECTURE ---
# These reflect real user behavior in the Indian context (Hinglish + Cultural nuances)
scenarios = {
    "greeting": ["Hi", "Hello", "Namaste", "Hey bot", "Ram Ram", "Sat Sri Akal", "Good evening", "Anyone there?"],
    "menu_browse": ["Show menu", "Menu card dikhao", "What's today's special?", "Aaj kya khane mein hai?", "List of dishes plz", "Show me the full menu"],
    "order_food": ["I want to order {}", "Ek {} mangwa do", "Get me one {}", "{} pack kar do", "Order for {}", "Can I get {} delivered?", "Mujhe {} khana hai"],
    "dietary_jain": ["Is there any jain food?", "Do you have jain {}", "Bina kanda lehsun ka khana milega?", "Is {} made without onion garlic?", "Jain options dikhao"],
    "dietary_healthy": ["Give me sugar free {}", "Low calorie options?", "Is {} oily?", "Salad options dikhao", "Healthy options list please"],
    "customization_spicy": ["Make {} very spicy", "Tikha banana please", "{} kam mirchi rakhna", "Don't put too much spice in {}", "Medium spicy dena"],
    "customization_extra": ["Extra sambar dena", "Extra onions and lemon please", "Pyaaz aur nimbu zyada dena", "Add extra cheese to {}", "Extra chutney packet dena"],
    "payment_query": ["Do you accept UPI?", "GPay chalega?", "Scanner kahan hai?", "Can I pay via PhonePe?", "Card accept karte ho?", "Bill online pay kar sakte hain?"],
    "billing_request": ["Bill le aao", "Check please", "How much is the total?", "Bill kitna hua?", "Get the final amount", "Kha liya, bill dikhao"],
    "table_booking": ["Table for 4 tonight", "Seat reserve karni hai", "Is there a table free for a birthday?", "Do you have a cabin?", "Reservation for 8 PM tonight"],
    "order_status": ["Where is my food?", "Khana kab tak aayega?", "Rider kahan pahuncha?", "Order status batana", "How much more time for my {}?", "Is my food ready?"],
    "delivery_instructions": ["Don't ring the bell", "Gate pe chhod dena", "Call me when you reach", "Leave at the security desk", "Bell mat bajana, bachcha so raha hai"],
    "complaint_quality": ["Food is too salty", "Khana thanda hai", "{} was not fresh", "Taste is bad today", "This is not what I ordered", "Baasi khana diya hai"],
    "complaint_service": ["Order is very late", "Waiting for {} since 1 hour", "Staff was rude", "Server ko bulao", "Very bad service"],
    "amenities_query": ["Is there parking?", "Do you have WiFi?", "Washroom kahan hai?", "Is there a kids area?", "Valet parking milega?"],
    "location_query": ["Where are you located?", "Aapka address kya hai?", "Restaurant kahan par hai?", "Send me the location link"],
    "opening_hours": ["Are you open now?", "What time do you close?", "Sunday ko open rehta hai?", "Is the kitchen open till 11 PM?"],
    "thanks": ["Thank you", "Dhanyawad", "Shukriya", "Thanks for the food", "Great service"],
    "farewell": ["Bye", "Goodbye", "See you soon", "Phir milenge", "Chalo bye"]
}

# --- 3. GENERATION ENGINE ---
def generate_dataset(size=12000):
    dataset = []
    id_counter = 1
    
    while len(dataset) < size:
        intent = random.choice(list(scenarios.keys()))
        pattern = random.choice(scenarios[intent])
        
        # Fill placeholders with relevant food items
        if "{}" in pattern:
            food = random.choice(all_items)
            query = pattern.format(food)
        else:
            query = pattern
            
        # Add "Indian SMS" style noise (Typos/Abbreviations)
        if random.random() > 0.8:
            noise_map = {"please": "plz", "order": "odr", "restaurant": "restro", "available": "avail", "thank you": "ty"}
            for word, replacement in noise_map.items():
                query = query.replace(word, replacement)

        # Mix the case
        case_roll = random.random()
        if case_roll > 0.9: query = query.upper()
        elif case_roll > 0.5: query = query.lower()

        dataset.append({
            "id": id_counter,
            "text": query,
            "label": intent,
            "metadata": {
                "language": "hinglish" if any(x in query.lower() for x in ["hai", "kya", "dena", "dikhao", "laga", "chahiye", "milega", "karo"]) else "english",
                "is_noisy": "plz" in query.lower() or "odr" in query.lower()
            }
        })
        id_counter += 1
    return dataset

# Generate and Save
final_data = generate_dataset(12500)
with open("indian_food_distilbert_dataset.json", "w", encoding='utf-8') as f:
    json.dump(final_data, f, indent=2, ensure_ascii=False)

print(f"Generated {len(final_data)} samples.")
class DataExtractorAgent:
    def __init__(self, db):
        self.db = db

    def get_phone_by_names(self, names):
        return self.db.get_phone_by_names(names)

    def get_best_phone(self, key=None, max_price=None):
        phones = self.db.get_all_phones()
        if max_price:
            phones = [p for p in phones if p['price'] and p['price'] <= max_price]

        if key == "battery":
            phones.sort(key=lambda x: int(x['battery'].replace('mAh','')), reverse=True)
        elif key == "ram":
            phones.sort(key=lambda x: int(x['ram'].replace('GB','')), reverse=True)
        elif key == "price":
            phones.sort(key=lambda x: x['price'])
        return phones[0] if phones else None


class ReviewGeneratorAgent:
    def generate_comparison(self, phones):
        if len(phones) != 2:
            return "Please specify two Samsung models to compare."
        p1, p2 = phones
        return (f"Display: {p1['model_name']} has {p1['display']}, {p2['model_name']} has {p2['display']}. "
                f"Ram: {p1['model_name']} has {p1['ram']}, {p2['model_name']} has {p2['ram']}. "
                f"Price: {p1['model_name']} has {p1['price']}, {p2['model_name']} has {p2['price']}.")

    def generate_best_phone_message(self, phone, key=None):
        if not phone:
            return "No phone found for this query."
        return f"The best phone by {key} is {phone['model_name']} with {phone[key]}."

    def generate_specs_message(self, phone):
        if not phone:
            return "Phone not found."
        return (f"{phone['model_name']} specs: Display {phone['display']}, "
                f"Battery {phone['battery']}, Camera {phone['camera_main']} + {phone['camera_selfie']}, "
                f"RAM {phone['ram']}, Storage {phone['storage']}, Processor {phone['processor']}, "
                f"Price {phone['price']}.")

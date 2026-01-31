import json

file_path = 'all_data.json'

with open(file_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

variants = [item for item in data if item.get('model') == 'parfumes.productvariant']

seen = {}
duplicates = []

for variant in variants:
    fields = variant['fields']
    # keys are likely integers in the json if they are IDs, but let's check
    product_id = fields.get('product')
    size_ml = fields.get('size_ml')
    
    key = (product_id, size_ml)
    
    if key in seen:
        duplicates.append((variant, seen[key]))
    else:
        seen[key] = variant

if duplicates:
    print(f"Found {len(duplicates)} duplicates.")
    for dup, original in duplicates:
        print(f"Duplicate: PK {dup['pk']} (Product: {dup['fields']['product']}, Size: {dup['fields']['size_ml']}) conflicts with PK {original['pk']}")
else:
    print("No duplicates found.")

import json

def is_smile(name):
    with open('data/smiles.json', 'r', encoding='utf-8') as fh:
        default_smile_data = json.load(fh)['smiles']
    with open('data/custom_smiles.json', 'r', encoding='utf-8') as fh:
        custom_smile_data = json.load(fh)['smiles']

    for smile in default_smile_data:
        if name == smile['name']:
            return smile['url']
    
    for smile in custom_smile_data:
        if name == smile['name']:
            return 'http://127.0.0.1:3080/smiles/' + smile['url']

    return 'not found'
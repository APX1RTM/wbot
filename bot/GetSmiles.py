import requests
import json


def get_smiles(var=False):
    if var:
        smile_data = requests.get('https://dh8dsek9qvflw.cloudfront.net/emote_packs/01K34F5GERPBEYNJVQ6R780YVB.json').json()['emotes']

        clear_smile_data = {"smiles": []}

        for smile in smile_data:
            clear_smile_data["smiles"].append({
                "name": smile['name'],
                "url": f'https://dh8dsek9qvflw.cloudfront.net/emotes/{smile['id']}/1x.webp'
            })

        with open('data/smiles.json', 'w', encoding='utf-8') as fh:
            json.dump(clear_smile_data, fh, ensure_ascii=False)

        try:
            with open('data/custom_smiles.json', 'r', encoding='utf-8') as fh:
                json.load(fh)
        except:
            with open('data/custom_smiles.json', 'w', encoding='utf-8') as fh:
                json.load({"smiles": []}, fh, ensure_ascii=False)

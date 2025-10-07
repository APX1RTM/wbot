import re
from random import randint
from bot.IsSmile import is_smile

def replace_word_in_text(response, before_bot=False):
    regular_patterns = [
        r"\{\{\s*num.rnd\((\d+)\:(\d+)\)\s*\}\}",
        r":(\w+):"
    ]
    text = response
    temp = [[] for _ in range(len(regular_patterns))]
    result = ''
    for pattern in regular_patterns:
            if pattern == regular_patterns[0] and not before_bot:
                def find_word(match):
                    first = int(match.group(1))
                    second = int(match.group(2))
                    temp[0].append(str(randint(min(first, second), max(first, second))))
                    return '|{0}|'
                text = re.sub(pattern, find_word, text)
            elif pattern == regular_patterns[1] and before_bot:
                def find_word(match):
                    first = match.group(1)
                    smile = is_smile(first)
                    if smile != 'not found':
                        temp[1].append(f'<span data-testid="emoji-container"><img class="smile" data-testid="emoji-image" src="{smile}"></span>')
                    return '|{1}|'
                text = re.sub(pattern, find_word, text)
    text = text.split('|')
    for element in text:
        if not element in ['{0}', '{1}']:
            if element != '':
                desc = re.sub('  ', ' ', element)
                result += desc
        for i in range(len(temp)):
            if element == "{" + str(i) + "}":
                result += temp[i][0]
                temp[i].pop(0)
                break
    return result

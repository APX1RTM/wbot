from threading import Thread
from bot.main import bot_client
from server.main import bot_server
from bot.GetSmiles import get_smiles



if __name__ == '__main__':
    get_smiles(False)
    Thread(target=bot_server, kwargs={'host': '0.0.0.0', 'port': 3080}, daemon=True).start()
    bot_client()

import requests
import json
import websocket
from threading import Thread
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from random import choice
from time import sleep
import os
from bot.Regular import replace_word_in_text


class wBot:
    # Функция, создающая объект бота
    def __init__(self, cookie, chat_id):
        self.session = requests.Session()
        retry = Retry(connect=3, backoff_factor=0.5)
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount('http://', adapter)
        self.session.mount('https://', adapter)
        self.cookie = cookie
        self.bot_id = ''
        self.bot_nickname = ''
        self.last_message_id = ''
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36"
        self.chat_id = chat_id
        self.ws_bridge_reboot_data = []
        self.command_user_timeout_template = []
        self.command_user_timeout_list = []
        self.command_timeout = []
        self.viewer_list = []


# -------------------------------------------------------------------------------------------------------------------------------------------------------------
# WS BRIDGE ---------------------------------------------------------------------------------------------------------------------------------------------------
# -------------------------------------------------------------------------------------------------------------------------------------------------------------

    def __start_ws_bridge(self):
        self.ws_bridge = websocket.WebSocketApp('ws://127.0.0.1:3080/ws',
                                                on_open=self.__start_ws_bridge_message,
                                                on_message=self.__read_ws_bridge_message
                                                )
        self.ws_bridge.run_forever()


    def __start_ws_bridge_message(self, ws):
        messages = self.session.get(f'https://chats-service.w.tv/api/v1/chats/{self.chat_id}/messages?user_lang=ru', headers={
            "Cookie": self.cookie,
            "User-Agent": self.user_agent
        }).json()["messages"]
        messages.reverse()
        for message in messages:
            user_id = message['sender']['userId']
            try:
                user_tag = message['sender']['tags'][0]
            except:
                user_tag = ''
            if user_id == self.bot_id:
                user_id = ''
                user_tag = 'TAG_BOT'
            self.ws_bridge_reboot_data.append({
                "Event": "MESSAGE",
                "Data": {
                    "UserId": user_id,
                    "UserName": message['sender']['nickname'],
                    "MessageId": message['messageId'],
                    "Content": replace_word_in_text(message['content'], before_bot=True),
                    "Mod": user_tag
                }
            })
        # self.ws_bridge_reboot_data.append({"Event":"MESSAGE",'UserId':'','UserName':self.bot_nickname, 'MessageId':'','Content':'Bot started!',"mod":'TAG_BOT'})
        for data in self.ws_bridge_reboot_data:
            ws.send(json.dumps(data))
    

    def run_timer_list(self):
        self.count_timer = 0
        self.timeout_array = []
        for user in self.viewer_list:
            self.timeout_array.extend(user)
        self.timeout_array.extend(self.command_timeout)
        while True:
            self.count_timer += 1
            for timeout in self.timeout_array:
                if timeout['next_use'] < self.count_timer and not timeout['allow']:
                    timeout['allow'] = True
            sleep(1)

    def __read_ws_bridge_message(self, ws, message):
        message_content = json.loads(message)
        if message_content['Event'] == 'GIVE_MESSAGES':

            messages = self.session.get(f'https://chats-service.w.tv/api/v1/chats/{self.chat_id}/messages?user_lang=ru', headers={
                "Cookie": self.cookie,
                "User-Agent": self.user_agent
            }).json()["messages"]
            filtered_messages = []
            for msg in messages:
                user_id = msg['sender']['userId']
                try:
                    user_tag = msg['sender']['tags'][0]
                except:
                    user_tag = ''
                if user_id == self.bot_id:
                    user_id = ''
                    user_tag = 'TAG_BOT'
                filtered_messages.append({
                    "UserId": user_id,
                    "UserName": msg['sender']['nickname'],
                    "MessageId": msg['messageId'],
                    "Content": msg['content'],
                    "Mod": user_tag
                })
            messages = filtered_messages
            save_i = 0
            message_id_last = ''
            self.ws_bridge_reboot_data.reverse()

            if self.ws_bridge_reboot_data[0]["Data"]["Content"] == 'Bot started!':
                message_id_last = self.ws_bridge_reboot_data[1]["Data"]["MessageId"]
            else:
                message_id_last = self.ws_bridge_reboot_data[0]["Data"]["MessageId"]
            
            messages.reverse()
            for i in range(len(messages)):
                if message_id_last == messages[i]["MessageId"]:
                    save_i = i + 1
                    break
            
            self.ws_bridge_reboot_data.reverse()
            while save_i < len(messages):
                user_id = messages[save_i]['UserId']
                user_tag = messages[save_i]['Mod']
                if user_id == self.bot_id:
                    user_id = ''
                    user_tag = 'TAG_BOT'
                self.ws_bridge_reboot_data.append({
                    "Event": "MESSAGE",
                    "Data": {
                        "UserId": user_id,
                        "UserName": messages[save_i]['UserName'],
                        "MessageId": messages[save_i]['MessageId'],
                        "Content": messages[save_i]['Content'],
                        "Mod": user_tag
                    }
                })
                save_i += 1
            for data in self.ws_bridge_reboot_data:
                ws.send(json.dumps(data))
        elif message_content['Event'] == 'GIVE_INFO':
            author_data = requests.get(f'https://streams-search-service.w.tv/api/v1/channels/{self.chat_id}').json()['channel']
            bot_data = requests.get(f'https://streams-search-service.w.tv/api/v1/channels/{self.bot_id}').json()['channel']
            data = {
                "Event": "INFO",
                "Data": {
                'AuthorId': self.chat_id,
                'AuthorName': author_data['name'],
                'AuthorAvatar': author_data['imageUrl'],
                'AuthorFollowers': author_data['followers'],
                'AuthorLive': author_data['live'],
                'AuthorVerified': author_data['verified'],
                'BotId': self.bot_id,
                'BotName': bot_data['name'],
                'BotAvatar': bot_data['imageUrl'],
                'BotVerified': bot_data['verified']
            }}
            ws.send(json.dumps(data))
        elif message_content['Event'] == 'GIVE_COMMANDS':
            with open('data/commands.json', 'r', encoding='utf-8') as fh:
                dirt_data = json.load(fh)
            
            for command in dirt_data:
                ws.send(json.dumps(
                    {
                        'Event': "COMMAND",
                        'Data': command
                    }))

# -------------------------------------------------------------------------------------------------------------------------------------------------------------
# END WS BRIDGE -----------------------------------------------------------------------------------------------------------------------------------------------
# -------------------------------------------------------------------------------------------------------------------------------------------------------------

# -------------------------------------------------------------------------------------------------------------------------------------------------------------
# WS BOT ------------------------------------------------------------------------------------------------------------------------------------------------------
# -------------------------------------------------------------------------------------------------------------------------------------------------------------

    # Функцияя, отвечающая за запуск бота (запуск осуществляется вручную)
    def start_bot(self):
        self.is_really_start = True
        with open('data/commands.json', 'r', encoding='utf-8') as fh:
            commands = json.load(fh)
            for command in commands:
                if command['timeout'] > 0:
                    if command['user']:
                        self.command_user_timeout_template.append({'user_id':'','id':command['id'],'time':command['timeout'],'next_use':0,'allow':True})
                    else:
                        self.command_timeout.append({'user_id':'0','id':command['id'],'time':command['timeout'],'next_use':0,'allow':True})
        i = 0
        while True:
            if i % 1800 == 0:
                try:
                    self.ws.close()
                    self.bot_thread.join()
                    self.bot_thread = Thread(target=self.__start_ws, daemon=True).start()
                except:
                    self.bot_thread = Thread(target=self.__start_ws, daemon=True).start()
            while self.bot_nickname == '':
                pass
            if self.is_really_start:
                Thread(target=self.__start_ws_bridge, daemon=True).start()
                Thread(target=self.run_timer_list, daemon=True).start()
                self.is_really_start = False
            sleep(1)
            i += 1

    # Функция, отвечающая за запуск веб-сокета
    def __start_ws(self):
        ws_key = self.session.post(f'https://chats-service.w.tv/api/v1/chats/{self.chat_id}/join?user_lang=ru', headers={
            "Cookie": self.cookie,
            "User-Agent": self.user_agent
        }).json()["token"]
        self.ws = websocket.WebSocketApp('wss://edge.ivschat.eu-central-1.amazonaws.com/',
                                    on_open=self.start_ws,
                                    on_message=self.read_message,
                                    on_close=lambda: None,
                                    header={"Sec-WebSocket-Protocol": ws_key}
                                    )
        self.ws.run_forever()

    # Функция отвечает за информирование об успешном запуске бота
    def start_ws(self, ws):
        if self.is_really_start:
            request_profile = self.session.get('https://profiles-service.w.tv/api/v1/profile?user_lang=ru', headers={
                "Cookie": self.cookie,
                "User-Agent": self.user_agent
            }).json()
            self.bot_id = request_profile['profile']['userId']
            self.bot_nickname = request_profile['profile']['nickname']
        #self.send_message('Электронная вычислительная машина запустила процесс автоматизированного ответа на ваши сообщения в чате https://w.tv')

    # Функция, отвечающая за чтение сообщений и ответы на них
    def read_message(self, ws, message):
        message_json = json.loads(message)
        if message_json['Type'] == 'MESSAGE':
            message_content = replace_word_in_text(json.loads(message_json["Content"])["content"], before_bot=True)
            message_id = message_json["RequestId"]
            message_user_id = message_json["Sender"]["UserId"]
            message_user_name = json.loads(message_json["Content"])["sender"]["nickname"]
            try:
                message_user_tag = json.loads(message_json["Content"])["sender"]["tags"][0]
            except:
                message_user_tag = ''

            if message_user_id == self.bot_id:
                self.ws_bridge.send(json.dumps({"Event":"MESSAGE","Data": {'UserId': '', 'UserName': message_user_name, 'MessageId': message_id, 'Content': message_content, "Mod": 'TAG_BOT'}}))
            else:
                self.ws_bridge.send(json.dumps({"Event":"MESSAGE","Data": {'UserId': message_user_id, 'UserName': message_user_name, 'MessageId': message_id, 'Content': message_content, "Mod": message_user_tag}}))

            message_content.lower()
            
            while message_content[0] == ' ':
                message_content = message_content[1:]
            if self.bot_id != message_user_id:
                if not message_user_id in self.viewer_list:
                    self.viewer_list.append(message_user_id)
                    self.command_user_timeout_list.extend(self.command_user_timeout_template)
                    self.command_user_timeout_list[-1]['user_id'] = message_user_id
                    self.timeout_array.append(self.command_user_timeout_list[-1])
                with open('data/commands.json', 'r', encoding='utf-8') as fh:
                    command_list = json.load(fh)
                message_content = message_content.lower()
                temp_var = False
                for command in command_list:
                    if type(command["command"]) == str:
                        cmd = [command['command']]
                    else:
                        cmd = command['command']
                        
                    if command['event'] == "AsIs" and message_content in cmd:
                        matched = True
                    elif command['event'] == "FirstContent" and message_content.split(' ')[0] in cmd:
                    
                        if message_content.split(' ')[0] == '!шар':
                            temp_var = True
                        matched = True
                    elif command['event'] == "InContent" and set(cmd) & set(message_content.split(' ')):
                        matched = True
                    elif command['event'] == 'DeleteMessage' and message_content in cmd:
                        matched = True
                        request_id = self.session.delete(f'https://chats-service.w.tv/api/v1/chats/{self.chat_id}/messages/{message_id}?user_lang=ru', headers={
                            "Cookie": self.cookie,
                            "User-Agent": self.user_agent
                        }).json()["message"]["messageId"]
                        self.last_message_id = request_id
                        self.ws.send(json.dumps({"Action":"SEND_MESSAGE","Content":"{\"messageId\":\""+request_id+"\",\"type\":\"MESSAGE_DELETED\",\"content\":\""+message_id+"\"}"}))
                    else:
                        matched = False

                    if matched:
                        response = replace_word_in_text(command['message'])
                        if command['timeout'] > 0:
                            for timeout in self.timeout_array:
                                if (timeout['user_id'] == message_user_id or timeout['user_id'] == '0') and timeout['id'] == command['id']:
                                    if timeout['allow']:
                                        timeout['allow'] = False
                                        timeout['next_use'] = self.count_timer + timeout['time']
                                    else:
                                        matched = False
                                    break
                    if matched:
                        if command['IsSound'] == True:
                            if 'http' != command['message'][:4]:
                                self.ws_bridge.send(json.dumps({"Event":"EVENT","Source": 'http://127.0.0.1:3080/sounds/'+command['message'], "Volume": command['volume']}))
                            else:
                                self.ws_bridge.send(json.dumps({"Event":"EVENT","Source": command['message'], "Volume": command['volume']}))
                            break
                        if temp_var:
                            response = get_magic()
                        if command.get('mention'):
                            self.send_message(response, mention=message_user_name)
                        elif command.get('answer'):
                            self.send_message(response, reply=message_id)
                        else:
                            self.send_message(response)
                        break

# -------------------------------------------------------------------------------------------------------------------------------------------------------------
# END WS BOT --------------------------------------------------------------------------------------------------------------------------------------------------
# -------------------------------------------------------------------------------------------------------------------------------------------------------------

    # Функция, отвечающая за отправку сообщений
    def send_message(self, message, reply='', mention=''):
        if reply != '':
            send_data = {"content": message, "replyToMessageId": reply}
        else:
            send_data = {"content": message}
        
        if mention != '':
            send_data['content'] = mention + message
        
        request_id = self.session.post(f'https://chats-service.w.tv/api/v1/chats/{self.chat_id}/messages?user_lang=ru', headers={
            "Cookie": self.cookie,
            "User-Agent": self.user_agent
        }, data=send_data).json()["message"]["messageId"]
        self.last_message_id = request_id
        self.ws.send(json.dumps({"Action":"SEND_MESSAGE","Content":"{\"messageId\":\""+request_id+"\",\"type\":\"MESSAGE\",\"content\":\""+message+"\"}"}))

# Функция, отправщающая случайную фразу
def get_magic():
    predictions = [
        'Это точно случится!',
        'Да!',
        'Это возможно случится',
        'Хм... Повтори вопрос',
        'Это точно не произйдёт',
        'Шанс, что это случится, крайне высок!',
        'Даже не надейся!',
        'Не знаю...',
        'Я думаю, стоит попробовать',
        'Ты уверен, что это тебе надо?',
        'Нет!',
        'Здесь даже я бессилен!',
        'Это должно случиться сегодня!',
        'Не раньше, чем через год',
        'Это никогда не произойдёт!',
        'Я не знаю, случится это или нет'
    ]

    return choice(predictions)


def bot_client():
    try:
        os.mkdir('logs')
    except:
        pass
    # Получаем нужные токены из файла для подключения к чату
    with open('data/token.json', 'r') as fh:
        token_list = json.load(fh)
        cookie = token_list["Cookie"]
        chat = token_list["ChatId"]
    # Создаем объект бота
    bot = wBot(cookie=cookie, chat_id=chat)
    # Запускаем бота
    bot.start_bot()

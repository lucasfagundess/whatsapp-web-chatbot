import time
import pathlib
import sqlite3
import pyperclip
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

# --- CONFIGURAÇÕES DE TESTE ---
# Deixe vazio "" para responder a qualquer pessoa, ou coloque seu nome para testar
ONLY_RESPOND_TO = "Lucas Fagundes"

# --- CONFIGURAÇÕES ---
DB_FILE = "chatbot_data.db"


class DatabaseManager:
    """Gerencia todas as operações de banco de dados SQLite (Zero Instalação)."""
    
    def __init__(self, db_file):
        self.db_file = db_file
        self._create_tables()

    def _create_tables(self):
        """Cria as tabelas necessárias se não existirem."""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS CONTATO_CHATBOT (
                    CONTATO TEXT PRIMARY KEY
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS REGISTRO_CHATBOT (
                    ID INTEGER PRIMARY KEY AUTOINCREMENT,
                    CONTATO TEXT,
                    MENSAGEM_ENVIADA TEXT,
                    MENSAGEM_RECEBIDA TEXT,
                    CONTEXTO TEXT,
                    DATETIME_MENSAGEM_RECEBIDA DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def _execute_query(self, query, params=None, fetch=False):
        try:
            with sqlite3.connect(self.db_file) as conn:
                cursor = conn.cursor()
                cursor.execute(query, params or [])
                if fetch:
                    return cursor.fetchall()
                conn.commit()
        except sqlite3.Error as e:
            print(f"Erro no SQLite: {e}")
            return None

    def clean_inactive_sessions(self, minutes=20):
        """Exclui sessões sem interação há mais de X minutos."""
        query = """
            DELETE FROM REGISTRO_CHATBOT 
            WHERE DATETIME_MENSAGEM_RECEBIDA < datetime('now', 'localtime', ?)
        """
        # SQLite usa o formato '-20 minutes'
        self._execute_query(query, [f"-{minutes} minutes"])

    def get_last_context(self, contact):
        query = """
            SELECT CONTEXTO FROM REGISTRO_CHATBOT 
            WHERE CONTATO = ? 
            ORDER BY DATETIME_MENSAGEM_RECEBIDA DESC LIMIT 1
        """
        result = self._execute_query(query, [contact], fetch=True)
        return result[0][0] if result and result[0][0] else "Boas vindas"

    def insert_contact(self, contact):
        query = "INSERT OR IGNORE INTO CONTATO_CHATBOT (CONTATO) VALUES (?)"
        self._execute_query(query, [contact])

    def save_log(self, contact, sent_msg, recv_msg, context):
        query = """
            INSERT INTO REGISTRO_CHATBOT (CONTATO, MENSAGEM_ENVIADA, MENSAGEM_RECEBIDA, CONTEXTO)
            VALUES (?, ?, ?, ?)
        """
        self._execute_query(query, [contact, sent_msg, recv_msg, context])

    def delete_session(self, contact):
        query = "DELETE FROM REGISTRO_CHATBOT WHERE CONTATO = ?"
        self._execute_query(query, [contact])


class WhatsAppBot:
    """Encapsula a lógica de automação do Selenium."""
    
    def __init__(self):
        self.options = webdriver.ChromeOptions()
        self.options.add_argument("start-maximized")
        session_path = str(pathlib.Path("./chrome-data").resolve())
        self.options.add_argument(f"user-data-dir={session_path}")
        self.driver = webdriver.Chrome(service=Service(), options=self.options)
        self.wait = WebDriverWait(self.driver, 60)

    def load_whatsapp(self):
        self.driver.get('https://web.whatsapp.com/')
        print("Aguardando login...")
        self.wait.until(EC.presence_of_element_located((By.XPATH, "//div[@id='pane-side']")))
        print("Login validado.")

    def filter_unread(self):
        try:
            unread_filter = self.wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@aria-label="Conversas não lidas" or contains(., "Não lidas")]')))
            unread_filter.click()
        except: pass

    def send_multiline_message(self, text_content):
        if not text_content: return
        try:
            input_xpath = '//div[@aria-placeholder="Digite uma mensagem" or @aria-placeholder="Type a message"]'
            input_box = self.wait.until(EC.presence_of_element_located((By.XPATH, input_xpath)))
            
            formatted_text = text_content.replace(';', '\n')
            pyperclip.copy(formatted_text)
            
            input_box.click()
            time.sleep(0.5)
            input_box.send_keys(Keys.CONTROL + 'v')
            time.sleep(0.8)
            input_box.send_keys(Keys.ENTER)
            print("Mensagem enviada.")
        except Exception as e: print(f"Erro ao enviar: {e}")

    def get_last_message(self):
        try:
            time.sleep(1)
            messages = self.driver.find_elements(By.XPATH, '//div[@role="row"]//div[contains(@class, "copyable-text")]')
            return messages[-1].find_element(By.XPATH, './/span[@dir]').text if messages else ""
        except: return ""

# --- LÓGICA DE NEGÓCIO ---

def process_response_logic(received_message, current_context):
    menus = {
        'Menu principal': (
            "*Menu Principal - Lucas Fagundes* 🚀;"
            ";"
            "1️⃣ - Ver meu Portfólio (GitHub);"
            "2️⃣ - Conectar no LinkedIn;"
            "3️⃣ - Sites de IA e RPA;"
            "0️⃣ - Finalizar Atendimento"
        ),
        'Portfolio': (
            "*Meu Repositório GitHub* 💻;"
            "🔗 https://github.com/lucasfagundess/;"
            ";"
            "9️⃣ - Voltar ao Menu Inicial;"
            "0️⃣ - Finalizar Atendimento"
        ),
        'LinkedIn': (
            "*Meu Perfil Profissional* 🤝;"
            "🔗 https://www.linkedin.com/in/lucasfagundesdasilva/;"
            ";"
            "9️⃣ - Voltar ao Menu Inicial;"
            "0️⃣ - Finalizar Atendimento"
        ),
        'IA_RPA': (
            "*Sites de IA e RPA* 🤖;"
            ";"
            "1️⃣ - Gemini;"
            "2️⃣ - ChatGPT;"
            "3️⃣ - BotCity;"
            "9️⃣ - Voltar ao Menu Inicial;"
            "0️⃣ - Finalizar Atendimento"
        ),
        'Gemini': (
            "*Gemini AI* ♊;"
            "🔗 https://gemini.google.com/;"
            ";"
            "8️⃣ - Voltar ao Menu Anterior;"
            "9️⃣ - Voltar ao Menu Inicial;"
            "0️⃣ - Finalizar Atendimento"
        ),
        'ChatGPT': (
            "*ChatGPT* 🤖;"
            "🔗 https://chatgpt.com/;"
            ";"
            "8️⃣ - Voltar ao menu anterior;"
            "9️⃣ - Voltar ao Menu Inicial;"
            "0️⃣ - Finalizar Atendimento"
        ),
        'BotCity': (
            "*BotCity RPA* ⚙️;"
            "🔗 https://www.botcity.dev/;"
            ";"
            "8️⃣ - Voltar ao menu anterior;"
            "9️⃣ - Voltar ao Menu Inicial;"
            "0️⃣ - Finalizar Atendimento"
        )
    }

    # Comandos Globais
    if received_message == '0':
        return 'Atendimento finalizado', 'Atendimento encerrado. Obrigado pelo contato!'
    
    if received_message == '9':
        return 'Menu principal', menus['Menu principal']

    if received_message == '8' and current_context in ['Gemini', 'ChatGPT', 'BotCity']:
        return 'IA_RPA', menus['IA_RPA']

    # Fluxo por Contexto
    if current_context == 'Boas vindas':
        welcome_prefix = "*Olá!*!;Eu sou o Loop, assistente virtual do Lucas.;"
        return 'Menu principal', welcome_prefix + menus['Menu principal']

    if current_context == 'Menu principal':
        if received_message == '1': return 'Portfolio', menus['Portfolio']
        if received_message == '2': return 'LinkedIn', menus['LinkedIn']
        if received_message == '3': return 'IA_RPA', menus['IA_RPA']
        
    if current_context == 'IA_RPA':
        if received_message == '1': return 'Gemini', menus['Gemini']
        if received_message == '2': return 'ChatGPT', menus['ChatGPT']
        if received_message == '3': return 'BotCity', menus['BotCity']
            
    # Mensagem de Erro Dinâmica
    msg_erro = "Opção inválida. "
    if current_context in ['Gemini', 'ChatGPT', 'BotCity']:
        msg_erro += "Digite *8* para voltar, *9* para o início ou *0* para sair."
    else:
        msg_erro += "Digite *9* para voltar ao início ou *0* para sair."
        
    return current_context, msg_erro

# --- EXECUÇÃO PRINCIPAL ---

def main():
    db = DatabaseManager(DB_FILE)
    bot = WhatsAppBot()
    bot.load_whatsapp()

    while True:
        try:
            db.clean_inactive_sessions(minutes=20)
            bot.filter_unread()
            time.sleep(2)
            
            unread_icons = bot.driver.find_elements(By.XPATH, "//div[@role='gridcell']//span[contains(@aria-label, 'lida') or contains(@aria-label, 'Unread')]")
            
            for icon in unread_icons:
                try:
                    chat_row = icon.find_element(By.XPATH, "./ancestor::div[@role='row']")
                    contact_name = chat_row.find_element(By.XPATH, ".//span[@dir='auto']").text
                    
                        
                    if ONLY_RESPOND_TO and (ONLY_RESPOND_TO not in contact_name):
                        continue
                        
                    print(f"Processando: {contact_name}")
                    chat_row.click()
                    
                    db.insert_contact(contact_name)
                    received = bot.get_last_message()
                    context = db.get_last_context(contact_name)
                    
                    new_context, response_text = process_response_logic(received, context)
                    bot.send_multiline_message(response_text)
                    
                    if new_context == 'Atendimento finalizado':
                        db.delete_session(contact_name)
                    else:
                        db.save_log(contact_name, response_text, received, new_context)
                    
                    webdriver.ActionChains(bot.driver).send_keys(Keys.ESCAPE).perform()
                    time.sleep(1)
                    bot.filter_unread() 

                except Exception as e:
                    print(f"Erro no chat: {e}")
                    continue
                
        except Exception as e:
            print(f"Erro principal: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
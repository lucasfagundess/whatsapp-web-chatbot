# 🤖 WhatsApp RPA Chatbot com Python & Selenium

Este é um projeto de **RPA (Robotic Process Automation)** que transforma o WhatsApp Web em um assistente virtual inteligente. O bot gerencia fluxos de conversa (menus), mantém o contexto das mensagens utilizando um banco de dados local e automatiza a interação com usuários de forma eficiente.

---

## 🛠️ Tecnologias Utilizadas

* **Python 3.x**: Linguagem principal.
* **Selenium**: Automação da interface do WhatsApp Web.
* **SQLite3**: Armazenamento de logs e controle de estado (contexto) das conversas.
* **PyperClip**: Manipulação da área de transferência para envio de mensagens multi-linha.
* **Pathlib**: Gerenciamento inteligente de caminhos de arquivos.

---

## ✨ Funcionalidades

* **Gestão de Contexto:** O bot lembra em qual menu o usuário está (ex: se ele está no "Menu Principal" ou dentro de "IA e RPA").
* **Banco de Dados Local:** Utiliza SQLite (Zero Instalação) para salvar logs de mensagens e estados de sessão.
* **Limpeza Automática:** Sessões inativas por mais de 20 minutos são limpas para manter o banco leve.
* **Filtro de Unread:** O bot foca apenas em conversas com mensagens não lidas.
* **Trava de Segurança:** Configuração simples para restringir quem o bot deve responder (ideal para testes).

---

## 🚀 Como Configurar e Rodar

### 1. Instale as dependências
Certifique-se de ter o Python instalado e execute:
```bash
pip install -r requirements.txt
```

2. Prepare o ambiente
O bot criará automaticamente uma pasta chamada chrome-data. Ela serve para salvar sua sessão do WhatsApp, assim você não precisa ler o QR Code toda vez que iniciar o script.

3. Execute o Bot
python seu_arquivo.py

🧪 Como realizar o teste (No seu próprio número)
Para garantir que o bot não responda a todos os seus contatos acidentalmente durante o desenvolvimento, ele possui uma trava de segurança.

Siga estes passos para testar com você mesmo:

1. No topo do código, localize a variável:
ONLY_RESPOND_TO = "Lucas Fagundes"

2. Substitua "Lucas Fagundes" pelo seu nome exatamente como aparece no seu perfil do WhatsApp ou pelo nome de um contato específico que você usará para teste.
- Dica: Se quiser que ele responda a qualquer pessoa, deixe vazio: ONLY_RESPOND_TO = "".

3. Abra o seu WhatsApp no celular e mande uma mensagem para você mesmo (conversa de "Anotações").

4. No computador, clique com o botão direito na sua própria conversa e selecione "Marcar como não lida".

5. O bot identificará o ícone de mensagem não lida, verificará se o nome coincide com a sua trava de segurança e iniciará o atendimento automaticamente.

📁 Estrutura do Banco de Dados
O bot utiliza duas tabelas principais:
- CONTATO_CHATBOT: Armazena a lista de contatos que já interagiram.
- REGISTRO_CHATBOT: Armazena o histórico de mensagens, o contexto atual e o timestamp.

⚠️ Observações Importantes
- Interface: O bot utiliza XPATHs para localizar elementos no WhatsApp Web. Caso o WhatsApp atualize o layout, esses seletores podem precisar de ajustes.
- Multilinha: O bot usa o caractere ; no dicionário de menus para representar uma quebra de linha (\n).
- Segurança: Nunca suba a pasta chrome-data para o GitHub (o arquivo .gitignore incluído neste projeto já trata disso).

📄 Licença
Este projeto está sob a licença MIT. Sinta-se livre para usar e adaptar.

Desenvolvido por Lucas Fagundes 🚀


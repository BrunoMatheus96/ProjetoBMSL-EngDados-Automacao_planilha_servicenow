# Índice
- [Acessar o terminal](#orientações-para-acessar-o-terminal)
- [Criar ambiente virtual](#orientações-para-criar-o-ambiente-virtual)
- [Instalar dependências](#orientações-para-instalar-as-dependências-do-requirementstxt)
- [Rodar automação](#orientações-para-rodar-a-automação)
<br><br>
# Orientações
## Orientações para acessar o terminal
- Existem dois jeitos de abrir o terminal:

    1️⃣

    ![terminal_cabecalho](src/uteis/imagens/terminal_cabecalho.png)
    ![terminal_cabecalho](src/uteis/imagens/novo_terminal.png)

    2️⃣

    ![terminal_cabecalho](src/uteis/imagens/terminal_icone.png)
    
- Imagem do terminal já aberto
    ![terminal_cabecalho](src/uteis/imagens/terminal_aberto.png)

>🔎Com o terminal aberto podemos seguir para as demias orientações

## Orientações para criar o ambiente virtual
>🔎Ações devem ocorrer no terminal
- Criar o ambiente virtual
    ```bash
    python -m venv venv
    ```
- Ativar o ambiente virtual
    ```bash
    venv/Scripts/activate
    ```
    - Se der erro com o comando acima, use o abaixo
        ```bash
        source venv/Scripts/activate
        ```

     OBS:  Se ativar corretamente vai aparecer algo assim:
    ```bash
    (venv) C:\Users\Bruno\controle_aulas> 
    ```
- Desativar o ambiente virtual
    ```bash
    deactivate
    ```
## Orientações para instalar as dependências do requirements.txt
>🔎Ações devem ocorrer no terminal
```bash
pip install -r requirements.txt
```
## Orientações para rodar a automação
- Para rodar o fluxo de automação basta:
    - Ter instalado o arquivo requirements.txt
    - Clicar no botão ▶️ da main
    ![terminal_cabecalho](src/uteis/imagens/botao_rodar_fluxo.png)

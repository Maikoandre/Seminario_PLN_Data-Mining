# Instruções de Instalação

Este guia irá ajudá-lo a configurar o ambiente necessário para executar o projeto.

## Pré-requisitos

- Python 3.x
- pip (gerenciador de pacotes do Python)

## Passos
### 1. Criar e activar um ambiente virtual

Execute o comando abaixo, na raiz do projeto para criar o ambiente virtual, com nome que você quiser.

```bash
python -m venv NOME
```
Logo após, ative o ambiente virtual usando o comando abaixo passando o nome que você escolheu antes.

1. No linux 
    ```bash
    source NOME/bin/activate
    ```
2. No Windows
    ```bash
    .\NOME\Scripts\Activate.ps1
    ```

### 2. Instalar as dependências

Execute o comando abaixo com o `ambiente virtual ativo` para instalar todas as bibliotecas Python necessárias listadas no arquivo `requirements.txt`.

```bash
pip install -r requirements.txt
```

### 3. Baixar o modelo spaCy

Este projeto utiliza o modelo `pt_core_news_lg` do spaCy. Para baixá-lo, execute o seguinte comando:

```bash
pip install https://github.com/explosion/spacy-models/releases/download/pt_core_news_lg-3.8.0/pt_core_news_lg-3.8.0-py3-none-any.whl
```

### 4. Instalar o Graphviz

O Graphviz é necessário para a visualização do mapa conceitual, para instalá-lo exute o comando referente ao seu sistema operacional.

#### No Linux (Debian/Ubuntu)

Abra o terminal e execute:

```bash
sudo apt-get update
sudo apt-get install graphviz
```

#### No Windows


Você deve baixar o instalador no [site oficial do Graphviz](https://graphviz.org/download/) e durante a  instalação, marcar a opção `Add Graphviz to the system PATH for all users` para adicionar o `bin` à variável de ambiente `PATH` do sistema. Após a instalação reinicie o computador.
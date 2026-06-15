# 🎓 Sistema Inteligente de Aproveitamento de Disciplinas

Um sistema web automatizado desenvolvido em Python para facilitar e agilizar o processo de transferência universitária. O sistema utiliza Inteligência Artificial (Processamento de Linguagem Natural) para comparar ementas, analisar cargas horárias e sugerir o aproveitamento de disciplinas acadêmicas.

Esta é uma versão consolidada em um **único arquivo** para facilitar o desenvolvimento, testes e implantação inicial.

---

## 🚀 Funcionalidades

* **Extração Automática de Texto:** Leitura inteligente de históricos escolares e matrizes curriculares em formatos PDF, DOCX e Imagens (via OCR).
* **Análise Semântica (IA):** Comparação de ementas utilizando o modelo `sentence-transformers`, identificando equivalência de conteúdos mesmo quando os nomes das disciplinas são diferentes.
* **Validação de Carga Horária:** Verificação automática se a matéria cursada atinge a carga horária mínima exigida (ex: 75% da grade de destino).
* **Geração de Parecer:** Classificação instantânea em *Aproveitamento Integral*, *Parcial* ou *Não Aproveitada*.
* **Documentação Automática:** Interface interativa do Swagger para testar os endpoints imediatamente.

---

## 🛠️ Tecnologias Utilizadas

* **FastAPI & Uvicorn:** Para a criação da API REST ágil e assíncrona.
* **Sentence-Transformers:** Modelo `paraphrase-multilingual-MiniLM-L12-v2` para extrair o significado real dos textos.
* **pdfplumber:** Para extração de texto de arquivos PDF.
* **python-docx:** Para leitura de arquivos do Word.
* **pytesseract & Pillow:** Para a camada de OCR (leitura de imagens JPG/PNG).

---

## 📁 Estrutura do Projeto

Por ser um protótipo focado em agilidade, o projeto precisa de apenas dois arquivos na mesma pasta:

```text
seu-projeto/
│
├── main.py              # Todo o código do sistema (API, OCR e IA)
└── requirements.txt     # Dependências do projeto


⚙️ Como Executar Localmente
1. Instale o Tesseract OCR (Obrigatório para Imagens)
Para que o sistema consiga ler fotos ou PDFs escaneados, você precisa do Tesseract instalado na sua máquina:

Windows: Baixe o instalador do Tesseract e adicione-o às variáveis de ambiente (PATH).

Linux (Ubuntu/Debian): sudo apt install tesseract-ocr tesseract-ocr-por

macOS: brew install tesseract

2. Instale as dependências do Python
Instale todas as bibliotecas necessárias rodando o comando abaixo no seu terminal: 

pip install fastapi uvicorn pdfplumber pytesseract Pillow python-docx sentence-transformers torch

3. Inicie o servidor
Execute o arquivo principal utilizando o Uvicorn:

uvicorn main:app --reload

4. Acesse e Teste
Abra o navegador no endereço abaixo para acessar a interface de testes (Swagger UI):
👉 http://127.0.0.1:8000/docs

📡 Como Testar o Endpoint (/analyze-transfer/)
Na página do Swagger (/docs), clique no endpoint POST /analyze-transfer/.

Clique no botão "Try it out".

Nos campos transcript_file e target_curriculum_file, faça o upload de dois arquivos (pode ser PDF, Imagem ou DOCX).

Clique em Execute.

O sistema irá processar os arquivos e retornar um JSON com o percentual de similaridade e o parecer final do aproveitamento.






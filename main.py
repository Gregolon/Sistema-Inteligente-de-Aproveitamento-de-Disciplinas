import pdfplumber
import io
import traceback
import re
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sentence_transformers import SentenceTransformer, util
import torch

app = FastAPI(title="EquivaTech API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("Carregando cérebro da IA...")
modelo_ia = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
print("IA Carregada com sucesso!")

GRADE_UNIPAR = [
    {"nome": "Extensão II", "ch": 40},
    {"nome": "OFICINA DE EMPREGABILIDADE E NETWORKING", "ch": 20},
    {"nome": "DIVERSIDADE CULTURAL, CIDADANIA E SUSTENTABILIDADE", "ch": 20},
    {"nome": "Programação de Computadores", "ch": 80},
    {"nome": "Engenharia de Requisitos", "ch": 80},
    {"nome": "Design Front End", "ch": 40},
    {"nome": "GESTÃO DE MODELAGEM DE NEGÓCIOS", "ch": 40},
    {"nome": "CÁLCULO", "ch": 40},
    {"nome": "GESTAO DE PROJETOS", "ch": 40},
    {"nome": "DESENVOLVIMENTO ORIENTADO A OBJETOS", "ch": 80},
    {"nome": "BANCO DE DADOS E SQL", "ch": 80},
    {"nome": "ANALISE E PROJETO DE SOFTWARE", "ch": 40},
    {"nome": "ANALISE DE DADOS COM PYTHON", "ch": 40},
    {"nome": "Desenvolvimento Back End", "ch": 80},
    {"nome": "Laboratório de Software I - Projeto", "ch": 40},
    {"nome": "Desenvolvimento Front End", "ch": 80},
    {"nome": "Performance de Banco de Dados", "ch": 40},
    {"nome": "ESG: Ambiental, Social e Governança", "ch": 40},
    {"nome": "EMPREENDEDORISMO E INOVACAO", "ch": 40},
    {"nome": "DEVOPS TOOLS", "ch": 40},
    {"nome": "DESENVOLVIMENTO MOBILE", "ch": 80},
    {"nome": "REDES DE COMPUTADORES", "ch": 60},
    {"nome": "CLOUD COMPUTING", "ch": 40},
    {"nome": "DESIGN PATTERNS AND SOFTWARE ARCHITECTURE", "ch": 80},
    {"nome": "TESTE E QUALIDADE DE SOFTWARE", "ch": 60},
    {"nome": "INTELIGÊNCIA ARTIFICIAL", "ch": 80},
    {"nome": "METODOLOGIAS ÁGEIS", "ch": 40},
    {"nome": "MACHING LEARNING", "ch": 60},
    {"nome": "CYBERSEGURANCA", "ch": 40},
]

@app.post("/upload-historico/")
async def receber_historico(arquivo: UploadFile = File(...)):
    try:
        conteudo_bytes = await arquivo.read()
        texto_completo = ""
        
        with pdfplumber.open(io.BytesIO(conteudo_bytes)) as pdf:
            for pagina in pdf.pages:
                texto = pagina.extract_text(layout=True)
                if texto:
                    texto_completo += texto + "\n"
        
        padrao_disciplina = re.compile(
            r"([A-Z]{2}\d{3})\s+(.*?)\s+(\d{2,3})\s+(\d{1,2})\s+([\d,.]+)?\s*(APR|REP|MAT|DIS|TRA)"
        )
        
        disciplinas_encontradas = []
        for linha in texto_completo.split('\n'):
            match = padrao_disciplina.search(linha)
            if match:
                situacao = match.group(6)
                if situacao in ["APR", "DIS"]:
                    disciplinas_encontradas.append({
                        "codigo": match.group(1),
                        "nome": match.group(2).strip(),
                        "carga_horaria": int(match.group(3)),
                    })
        
        nomes_unipar = [d["nome"] for d in GRADE_UNIPAR]
        embeddings_unipar = modelo_ia.encode(nomes_unipar, convert_to_tensor=True)
        
        # Lista onde vamos guardar os resultados estruturados
        resultados_analise = []
        
        for disc_aluno in disciplinas_encontradas:
            emb_aluno = modelo_ia.encode(disc_aluno["nome"], convert_to_tensor=True)
            similaridades = util.cos_sim(emb_aluno, embeddings_unipar)[0]
            
            melhor_indice = torch.argmax(similaridades).item()
            maior_score = similaridades[melhor_indice].item()
            melhor_materia_unipar = GRADE_UNIPAR[melhor_indice]
            
            status = "Negado"
            cor = "red"
            
            if maior_score >= 0.70:
                if disc_aluno["carga_horaria"] >= melhor_materia_unipar["ch"] * 0.75:
                    status = "Aprovada"
                    cor = "green"
                else:
                    status = "Parcial (CH Menor)"
                    cor = "amber"
            
            # Só adicionamos ao relatório se tiver o mínimo de relevância semântica
            if maior_score >= 0.40:
                resultados_analise.append({
                    "aluno_nome": disc_aluno['nome'],
                    "aluno_ch": disc_aluno['carga_horaria'],
                    "unipar_nome": melhor_materia_unipar['nome'],
                    "unipar_ch": melhor_materia_unipar['ch'],
                    "compatibilidade": round(maior_score * 100, 1),
                    "status": status,
                    "cor": cor
                })
                
        return {
            "status": "sucesso",
            "nome_do_arquivo": arquivo.filename,
            "analise": resultados_analise # Mandamos os dados puros para o Frontend trabalhar
        }
        
    except Exception as e:
        print(traceback.format_exc())
        return JSONResponse(status_code=500, content={"status": "erro", "mensagem": str(e)})
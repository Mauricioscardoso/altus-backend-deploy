from flask import Flask, jsonify
from flask_cors import CORS
app = Flask(__name__)
CORS(app)

# --- MOCK DE DADOS DA LISTA DE VAGAS ---
jobs = [
  {
    "id": 1,
    "title": "Engenheiro de Software Pleno",
    "description": "Atuação em projetos de automação industrial e desenvolvimento de soluções embarcadas.",
    "location": "São Leopoldo, RS",
    "job_type": "Efetivo",
    "benefits": "Plano de saúde, vale-alimentação, gympass.",
    "requirements": "Experiência com Python, C/C++, e sistemas embarcados.",
  },
  {
    "id": 2,
    "title": "Especialista de Automação para Hidrelétricas",
    "description": "Desenvolvimento e manutenção de sistemas de automação para geração de energia.",
    "location": "Porto Alegre, RS",
    "job_type": "Efetivo",
    "benefits": "Plano de saúde, auxílio-creche, vale-refeição.",
    "requirements": "Formação em Engenharia Elétrica ou Automação, experiência com SCADA.",
  },
  {
    "id": 3,
    "title": "Estagiário em Engenharia de Controle e Automação",
    "description": "Apoiar projetos de controle industrial e testes de sistemas.",
    "location": "São Leopoldo, RS",
    "job_type": "Estágio",
    "benefits": "Bolsa auxílio, vale-transporte, refeitório no local.",
    "requirements": "Estar cursando Engenharia de Controle e Automação a partir do 5º semestre.",
  }
]

# --- ROTA TESTE ---
@app.route('/')
def helo_world():
    return "BackEnd Flask rodando com sucesso!"

# --- ROTA PRINCIPAL PARA O FRONTEND ---
@app.route('/jobs', methods=['GET'])
def get_jobs():
    return jsonify(jobs)


if __name__ == '__main__':
    app.run(debug=True)

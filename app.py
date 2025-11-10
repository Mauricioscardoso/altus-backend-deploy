import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint
from flask_jwt_extended import create_access_token, JWTManager
from passlib.hash import pbkdf2_sha256 as sha26
from dotenv import load_dotenv
from datetime import datetime, timezone

load_dotenv()

app = Flask(__name__)
CORS(app)

app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY')
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'local_database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
jwt = JWTManager(app)

jobs_mock = [
    {
        "id": 1,
        "title": "Engenheiro de Software Pleno",
        "description": "Atuação em projetos de automação industrial...",
        "location": "São Leopoldo, RS", "job_type": "Efetivo",
        "benefits": "Plano de saúde, vale-alimentação, gympass.",
        "requirements": "Experiência com Python, C/C++, e sistemas embarcados.",
    },
    {
        "id": 2,
        "title": "Especialista de Automação para Hidrelétricas",
        "description": "Desenvolvimento e manutenção de sistemas...",
        "location": "Porto Alegre, RS", "job_type": "Efetivo",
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


class Usuario(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=True)
    role = db.Column(db.String(50), CheckConstraint("role IN ('gestor', 'rh', 'candidato')"), nullable=False,
                     server_default='candidato')
    created_at = db.Column(db.TIMESTAMP, default=lambda: datetime.now(timezone.utc))
    vagas_criadas = db.relationship('Vaga', back_populates='gestor', lazy=True)

    def set_password(self, password):
        self.password_hash = sha26.hash(password)

    def check_password(self, password):
        if not self.password_hash: return False
        return sha26.verify(password, self.password_hash)


class Vaga(db.Model):
    __tablename__ = 'jobs'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(100), nullable=True)
    job_type = db.Column(db.String(50), nullable=True)
    salaryRange = db.Column(db.String(50), nullable=True)
    status = db.Column(db.String(50), default='aberta')
    created_at = db.Column(db.TIMESTAMP, default=lambda: datetime.now(timezone.utc))
    gestor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    gestor = db.relationship('Usuario', back_populates='vagas_criadas')


# --- (Rota de Registro Interno) ---
@app.route('/api/auth/register-internal', methods=['POST'])
def register_internal():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', 'gestor')
    name = data.get('name', 'Usuário Teste')
    if not email or not password:
        return jsonify({"msg": "Email e senha são obrigatórios"}), 400
    if role not in ['gestor', 'rh']:
        return jsonify({"msg": "Perfil (role) deve ser 'gestor' ou 'rh'"}), 400
    if Usuario.query.filter_by(email=email).first():
        return jsonify({"msg": "Este e-mail já está cadastrado"}), 400
    novo_usuario = Usuario(email=email, role=role, name=name)
    novo_usuario.set_password(password)
    db.session.add(novo_usuario)
    db.session.commit()
    return jsonify({"msg": f"Usuário {role} criado com sucesso"}), 201


# --- (Rota de Registro Candidato) ---
@app.route('/api/auth/register-candidate', methods=['POST'])
def register_candidate():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')
    if not email or not password or not name:
        return jsonify({"msg": "Nome, e-mail e senha são obrigatórios"}), 400
    if Usuario.query.filter_by(email=email).first():
        return jsonify({"msg": "Este e-mail já está cadastrado"}), 400
    novo_candidato = Usuario(email=email, name=name, role='candidato')
    novo_candidato.set_password(password)
    db.session.add(novo_candidato)
    db.session.commit()
    return jsonify({"msg": "Cadastro realizado com sucesso! Você já pode fazer o login."}), 201


def _authenticate_user(email, password):
    if not email or not password:
        response = jsonify({"msg": "E-mail e senha são obrigatórios"})
        return (response, 400), None

    usuario = Usuario.query.filter_by(email=email).first()

    if not usuario or not usuario.check_password(password):
        response = jsonify({"msg": "E-mail ou senha inválidos"})
        return (response, 401), None

    return None, usuario


@app.route('/api/auth/login-internal', methods=['POST'])
def login_internal():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    error_response, usuario = _authenticate_user(email, password)
    if error_response:
        return error_response

    if usuario.role not in ['gestor', 'rh']:
        return jsonify({"msg": "Acesso não autorizado para este perfil"}), 403

    access_token = create_access_token(identity={'id': usuario.id, 'role': usuario.role})
    return jsonify({
        "msg": "Login bem-sucedido!",
        "access_token": access_token,
        "user": {"name": usuario.name, "email": usuario.email, "role": usuario.role}
    }), 200


@app.route('/api/auth/login-candidate', methods=['POST'])
def login_candidate():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    error_response, usuario = _authenticate_user(email, password)
    if error_response:
        return error_response

    if usuario.role != 'candidato':
        return jsonify({"msg": "Este portal é exclusivo para candidatos"}), 403

    access_token = create_access_token(identity={'id': usuario.id, 'role': usuario.role})
    return jsonify({
        "msg": "Login bem-sucedido!",
        "access_token": access_token,
        "user": {"name": usuario.name, "email": usuario.email, "role": usuario.role}
    }), 200

@app.route('/jobs', methods=['POST'])
def criar_vaga():
    data = request.get_json()
    nova_vaga = Vaga(
        title=data['title'],
        description=data.get('description'),
        location=data['location'],
        jobtype=data['jobType'],
        faixa_salarial=data.get('salaryRange')
    )
    db.session.add(nova_vaga)
    db.session.commit()
    return jsonify({"message": "Vaga criada com sucesso"}), 201


@app.route('/')
def hello_world():
    return "BackEnd Flask rodando com sucesso!"


with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
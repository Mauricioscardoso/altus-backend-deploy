import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint, ForeignKey
from flask_jwt_extended import create_access_token, JWTManager, jwt_required, get_jwt_identity
from passlib.hash import pbkdf2_sha256 as sha26
from dotenv import load_dotenv
from datetime import datetime, timezone

# --- Configuração Inicial (sem mudança) ---
load_dotenv()
app = Flask(__name__)
CORS(app)
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', '***Cs0707')
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'local_database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
jwt = JWTManager(app)

# --- Dados Mockados (Já não são usados pela /jobs) ---
jobs_mock = [
    # ... (dados antigos) ...
]


# --- Modelos do Banco de Dados (sem mudança) ---
# ... (class Usuario, class Vaga, class Candidatura) ...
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
    candidaturas_feitas = db.relationship('Candidatura', back_populates='candidato', lazy=True)

    def set_password(self, password): self.password_hash = sha26.hash(password)

    def check_password(self, password):
        if not self.password_hash: return False
        return sha26.verify(password, self.password_hash)


class Vaga(db.Model):
    __tablename__ = 'jobs'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(100), nullable=True)
    jobType = db.Column(db.String(50), nullable=True)
    salaryRange = db.Column(db.String(50), nullable=True)
    status = db.Column(db.String(50), default='aberta')
    created_at = db.Column(db.TIMESTAMP, default=lambda: datetime.now(timezone.utc))
    gestor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    location = db.Column(db.String(100), nullable=True)
    job_type = db.Column(db.String(100), nullable=True)
    salary_range = db.Column(db.String(100), nullable=True)
    gestor = db.relationship('Usuario', back_populates='vagas_criadas')
    candidaturas = db.relationship('Candidatura', back_populates='vaga', lazy=True)


class Candidatura(db.Model):
    __tablename__ = 'applications'
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.TIMESTAMP, default=lambda: datetime.now(timezone.utc))
    candidato_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    vaga_id = db.Column(db.Integer, db.ForeignKey('jobs.id'), nullable=False)
    candidato = db.relationship('Usuario', back_populates='candidaturas_feitas')
    vaga = db.relationship('Vaga', back_populates='candidaturas')


# --- Rotas de Auth, Login, etc (Sem mudança) ---
# ... (register_internal, register_candidate, _authenticate_user, login_internal, login_candidate) ...
@app.route('/api/auth/register-internal', methods=['POST'])
def register_internal():
    data = request.get_json()
    email, password = data.get('email'), data.get('password')
    role, name = data.get('role', 'gestor'), data.get('name', 'Usuário Teste')
    if not email or not password: return jsonify({"msg": "Email e senha são obrigatórios"}), 400
    if role not in ['gestor', 'rh']: return jsonify({"msg": "Perfil (role) deve ser 'gestor' ou 'rh'"}), 400
    if Usuario.query.filter_by(email=email).first(): return jsonify({"msg": "Este e-mail já está cadastrado"}), 400
    novo_usuario = Usuario(email=email, role=role, name=name)
    novo_usuario.set_password(password)
    db.session.add(novo_usuario)
    db.session.commit()
    return jsonify({"msg": f"Usuário {role} criado com sucesso"}), 201


@app.route('/api/auth/register-candidate', methods=['POST'])
def register_candidate():
    data = request.get_json()
    email, password, name = data.get('email'), data.get('password'), data.get('name')
    if not email or not password or not name: return jsonify({"msg": "Nome, e-mail e senha são obrigatórios"}), 400
    if Usuario.query.filter_by(email=email).first(): return jsonify({"msg": "Este e-mail já está cadastrado"}), 400
    novo_candidato = Usuario(email=email, name=name, role='candidato')
    novo_candidato.set_password(password)
    db.session.add(novo_candidato)
    db.session.commit()
    return jsonify({"msg": "Cadastro realizado com sucesso! Você já pode fazer o login."}), 201


def _authenticate_user(email, password):
    if not email or not password:
        return (jsonify({"msg": "E-mail e senha são obrigatórios"}), 400), None
    usuario = Usuario.query.filter_by(email=email).first()
    if not usuario or not usuario.check_password(password):
        return (jsonify({"msg": "E-mail ou senha inválidos"}), 401), None
    return None, usuario


@app.route('/api/auth/login-internal', methods=['POST'])
def login_internal():
    data = request.get_json()
    email, password = data.get('email'), data.get('password')
    error_response, usuario = _authenticate_user(email, password)
    if error_response: return error_response
    if usuario.role not in ['gestor', 'rh']: return jsonify({"msg": "Acesso não autorizado para este perfil"}), 403
    access_token = create_access_token(identity=str(usuario.id))
    return jsonify({
        "msg": "Login bem-sucedido!",
        "access_token": access_token,
        "user": {"name": usuario.name, "email": usuario.email, "role": usuario.role}
    }), 200


@app.route('/api/auth/login-candidate', methods=['POST'])
def login_candidate():
    data = request.get_json()
    email, password = data.get('email'), data.get('password')
    error_response, usuario = _authenticate_user(email, password)
    if error_response: return error_response
    if usuario.role != 'candidato': return jsonify({"msg": "Este portal é exclusivo para candidatos"}), 403
    access_token = create_access_token(identity=str(usuario.id))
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
        jobType=data['jobType'],
        salaryRange=data.get('salaryRange')
    )
    db.session.add(nova_vaga)
    db.session.commit()
    return jsonify({"message": "Vaga criada com sucesso"}), 201


@app.route('/')
def hello_world():
    return "BackEnd Flask (VERSÃO 5.0) rodando com sucesso!"


@app.route('/api/user/me', methods=['GET'])
@jwt_required()
def get_current_user():
    # ... (o seu código get_current_user) ...
    try:
        user_id_string = get_jwt_identity()
        usuario = Usuario.query.get(int(user_id_string))
        if not usuario: return jsonify({"msg": "Usuário não encontrado"}), 404
        return jsonify({
            "id": usuario.id,
            "name": usuario.name,
            "email": usuario.email,
            "role": usuario.role
        }), 200
    except Exception as e:
        return jsonify({"msg": "Erro ao buscar dados do usuário", "error": str(e)}), 500


# --- Rotas do Gestor (sem mudança) ---
@app.route('/api/gestor/vagas', methods=['POST'])
@jwt_required()
def criar_nova_vaga():
    # ... (o seu código criar_nova_vaga) ...
    try:
        user_id_string = get_jwt_identity()
        user_id = int(user_id_string)
        gestor = Usuario.query.get(user_id)
        if not gestor or gestor.role not in ['gestor', 'rh']:
            return jsonify({"msg": "Apenas gestores ou RH podem criar vagas"}), 403
        data = request.get_json()
        if not data.get('title') or not data.get('location') or not data.get('jobType'):
            return jsonify({"msg": "Título, localização e tipo de vaga são obrigatórios"}), 400
        nova_vaga = Vaga(
            title=data.get('title'),
            location=data.get('location'),
            job_type=data.get('jobType'),
            salary_range=data.get('salaryRange'),
            description=data.get('description'),
            status='aberta',
            gestor_id=user_id
        )
        db.session.add(nova_vaga)
        db.session.commit()
        return jsonify({"msg": "Vaga criada com sucesso!", "id": nova_vaga.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": "Erro ao criar vaga", "error": str(e)}), 500


@app.route('/api/gestor/vagas', methods=['GET'])
@jwt_required()
def get_gestor_vagas():
    # ... (o seu código get_gestor_vagas) ...
    try:
        user_id_string = get_jwt_identity()
        user_id = int(user_id_string)
        query = Vaga.query.filter_by(gestor_id=user_id)
        status = request.args.get('status')
        titulo = request.args.get('titulo')
        if status: query = query.filter_by(status=status)
        if titulo: query = query.filter(Vaga.title.ilike(f'%{titulo}%'))
        vagas = query.order_by(Vaga.created_at.desc()).all()
        vagas_list = []
        for vaga in vagas:
            vagas_list.append({
                "id": vaga.id,
                "title": vaga.title,
                "status": vaga.status,
                "created_at": vaga.created_at.isoformat(),
                "location": vaga.location,
                "job_type": vaga.job_type,
                "candidate_count": len(vaga.candidaturas)
            })
        return jsonify(vagas_list), 200
    except Exception as e:
        return jsonify({"msg": "Erro ao buscar vagas", "error": str(e)}), 500

@app.get("/api/vagas")
def listar_vagas_publicas():
    vagas = Vaga.query.all()
    return jsonify([
        {
            "id": v.id,
            "title": v.title,
            "location": v.location,
            "job_type": v.job_type,
            "status": v.status
        }
        for v in vagas
    ])

@app.get("/api/vagas/<int:id>")
def vaga_detalhes(id):
    vaga = Vaga.query.get_or_404(id)
    return jsonify({
        "id": vaga.id,
        "title": vaga.title,
        "location": vaga.location,
        "job_type": vaga.job_type,
        "status": vaga.status,
        "created_at": vaga.created_at,
        "description": vaga.description
    })


@app.route('/api/gestor/insights', methods=['GET'])
@jwt_required()
def get_gestor_insights():
    # ... (o seu código get_gestor_insights) ...
    try:
        user_id_string = get_jwt_identity()
        user_id = int(user_id_string)
        vagas = Vaga.query.filter_by(gestor_id=user_id).all()
        insights = []
        insights.append({
            "id": "insight_1", "type": "info", "icon": "📊",
            "title": "Tempo Médio de Fechamento", "message": "~45 dias"
        })
        for vaga in vagas:
            days_open = (datetime.now(timezone.utc) - vaga.created_at).days
            if vaga.status == 'aberta' and len(vaga.candidaturas) == 0 and days_open > 14:
                insights.append({
                    "id": f"insight_vaga_{vaga.id}_atraso", "type": "alerta", "icon": "⚠️",
                    "title": "Alerta de Atraso",
                    "message": f"A vaga '{vaga.title}' está aberta há {days_open} dias com 0 candidatos."
                })
            if 'Engenheiro' in vaga.title and 'Java' not in (vaga.description or ''):
                insights.append({
                    "id": f"insight_vaga_{vaga.id}_rec", "type": "recomendacao", "icon": "💡",
                    "title": "Recomendação IA",
                    "message": f"Considere adicionar 'Java' às skills da vaga '{vaga.title}'."
                })
        return jsonify(insights), 200
    except Exception as e:
        return jsonify({"msg": "Erro ao gerar insights", "error": str(e)}), 500


# --- Inicialização ---
with app.app_context():
    db.create_all()
if __name__ == '__main__':
    app.run(debug=True, port=5000)

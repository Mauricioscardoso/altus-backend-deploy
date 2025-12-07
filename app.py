import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint, ForeignKey
from flask_jwt_extended import create_access_token, JWTManager, jwt_required, get_jwt_identity
from passlib.hash import pbkdf2_sha256 as sha26
from dotenv import load_dotenv
from datetime import datetime, timezone
from werkzeug.utils import secure_filename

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


UPLOAD_FOLDER = "uploads/curriculos"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# --- Modelos do Banco de Dados (sem mudança) ---
# ... (class Usuario, class Vaga, class Candidatura) ...
class Usuario(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=True)

    # 🔹 Campos opcionais do perfil do candidato
    telefone = db.Column(db.String(20), nullable=True)
    localizacao = db.Column(db.String(120), nullable=True)
    curriculo_pdf = db.Column(db.String(255), nullable=True)  # caminho do arquivo / nome do arquivo

    role = db.Column(
        db.String(50),
        CheckConstraint("role IN ('gestor', 'rh', 'candidato')"),
        nullable=False,
        server_default='candidato'
    )

    created_at = db.Column(db.TIMESTAMP, default=lambda: datetime.now(timezone.utc))

    vagas_criadas = db.relationship('Vaga', back_populates='gestor', lazy=True)
    candidaturas_feitas = db.relationship('Candidatura', back_populates='candidato', lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = sha26.hash(password)

    def check_password(self, password):
        if not self.password_hash:
            return False
        return sha26.verify(password, self.password_hash)


class Vaga(db.Model):
    __tablename__ = 'jobs'

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(100), nullable=True)
    job_type = db.Column(db.String(100), nullable=True)
    salary_range = db.Column(db.String(100), nullable=True)

    status = db.Column(db.String(50), default='aberta')
    created_at = db.Column(db.TIMESTAMP, default=lambda: datetime.now(timezone.utc))

    # Relacionamento com gestor
    gestor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    gestor = db.relationship('Usuario', back_populates='vagas_criadas')

    # Relacionamento com candidaturas
    candidaturas = db.relationship('Candidatura', back_populates='vaga', lazy=True, cascade="all, delete-orphan")


class Candidatura(db.Model):
    __tablename__ = 'applications'

    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.TIMESTAMP, default=lambda: datetime.now(timezone.utc))

    candidato_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    vaga_id = db.Column(db.Integer, db.ForeignKey('jobs.id'), nullable=False)

    # Dados capturados do candidato no momento da candidatura
    telefone = db.Column(db.String(20), nullable=False)
    localizacao = db.Column(db.String(120), nullable=False)
    curriculo_pdf = db.Column(db.String(255), nullable=False)  # caminho/arquivo salvo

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


@app.route('/api/candidaturas/<int:vaga_id>', methods=['POST'])
@jwt_required()
def criar_candidatura(vaga_id):

    user_id = get_jwt_identity()

    telefone = request.form.get('telefone')
    localizacao = request.form.get('localizacao')
    arquivo = request.files.get('curriculo_pdf')

    if not telefone or not localizacao:
        return jsonify({"msg": "telefone e localizacao são obrigatórios."}), 400

    if not arquivo:
        return jsonify({"msg": "É obrigatório enviar um currículo em PDF."}), 400

    if not arquivo.filename.lower().endswith('.pdf'):
        return jsonify({"msg": "Envie um arquivo PDF válido."}), 400

    vaga = Vaga.query.get(vaga_id)
    if not vaga:
        return jsonify({"msg": "Vaga não encontrada."}), 404

    # Impedir duplicação
    candidatura_existente = Candidatura.query.filter_by(
        candidato_id=user_id,
        vaga_id=vaga_id
    ).first()

    if candidatura_existente:
        return jsonify({"msg": "Você já se candidatou para esta vaga."}), 409

    # Nome seguro
    filename = secure_filename(f"user_{user_id}_{int(datetime.now().timestamp())}.pdf")
    path = os.path.join(UPLOAD_FOLDER, filename)
    arquivo.save(path)

    candidatura = Candidatura(
        candidato_id=user_id,
        vaga_id=vaga_id,
        telefone=telefone,
        localizacao=localizacao,
        curriculo_pdf=path,
        created_at=datetime.now(timezone.utc)
    )

    db.session.add(candidatura)
    db.session.commit()

    return jsonify({"msg": "Candidatura enviada com sucesso!"}), 201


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
        job_type=data['job_type'],
        salary_range=data.get('salary_range')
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
    try:
        user_id_string = get_jwt_identity()
        usuario = Usuario.query.get(int(user_id_string))
        if not usuario:
            return jsonify({"msg": "Usuário não encontrado"}), 404

        return jsonify({
            "id": usuario.id,
            "name": usuario.name,
            "email": usuario.email,
            "role": usuario.role,
            "telefone": usuario.telefone,
            "localizacao": usuario.localizacao,
            "curriculo_pdf": usuario.curriculo_pdf  # caminho do arquivo salvo
        }), 200

    except Exception as e:
        return jsonify({
            "msg": "Erro ao buscar dados do usuário",
            "error": str(e)
        }), 500


@app.route('/api/user/me', methods=['PUT'])
@jwt_required()
def update_current_user():
    try:
        user_id = int(get_jwt_identity())
        usuario = Usuario.query.get(user_id)

        if not usuario:
            return jsonify({"msg": "Usuário não encontrado"}), 404

        # Como estamos usando multipart/form-data, usamos request.form
        data = request.form
        file = request.files.get("curriculo_pdf")

        # Campos que podem ser alterados pelo usuario
        name = data.get("name")
        telefone = data.get("telefone")
        localizacao = data.get("localizacao")

        # 1) Atualização de Nome
        if name is not None and name.strip() != "":
            usuario.name = name.strip()

        # 2) Validação e atualização de TELEFONE

        if telefone is not None and telefone.strip() != "":

            telefone_str = str(telefone)

            # Mantém apenas números
            telefone_numerico = ''.join(ch for ch in telefone_str if ch.isdigit())

            # Telefone deve ter 11 dígitos
            if len(telefone_numerico) != 11:
                return jsonify({
                    "msg": "Telefone inválido. Use exatamente 11 dígitos (ex: 11987654321)."
                }), 400

            # Lista de DDD válidos
            DDDS_VALIDOS = {
                "11","12","13","14","15","16","17","18","19",
                "21","22","24","27","28",
                "31","32","33","34","35","37","38",
                "41","42","43","44","45","46",
                "47","48","49",
                "51","53","54","55",
                "61","62","64","63","65","66","67","68","69",
                "71","73","74","75","77","79",
                "81","87","82","83","84","85","88","86","89",
                "91","93","94","92","97","95","96","98","99"
            }

            ddd = telefone_numerico[:2]

            if ddd not in DDDS_VALIDOS:
                return jsonify({"msg": "DDD inválido."}), 400

            # Celular deve começar com 9 (ex: 1199XXXXXXX)
            if telefone_numerico[2] != "9":
                return jsonify({
                    "msg": "O número deve começar com 9 após o DDD (ex: 1199XXXXXXX)."
                }), 400

            # Persistir no banco
            usuario.telefone = telefone_numerico

        # 3) Atualização da LOCALIZAÇÃO
        if localizacao is not None:
            usuario.localizacao = localizacao

        # 4) Upload do CURRÍCULO PDF
        if file:
            filename = f"{user_id}_curriculo.pdf"
            folder = "uploads/curriculos"

            # cria a pasta se não existir
            os.makedirs(folder, exist_ok=True)

            filepath = os.path.join(folder, filename)

            file.save(filepath)
            usuario.curriculo_pdf = filename

        # Salva no banco
        db.session.commit()

        return jsonify({"msg": "Perfil atualizado com sucesso!"}), 200

    except Exception as e:
        print("UPDATE ERROR:", e)
        return jsonify({
            "msg": "Erro ao atualizar perfil",
            "error": str(e)
        }), 500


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

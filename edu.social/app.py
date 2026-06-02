from flask import Flask, render_template, request, redirect, url_for, session, jsonify, make_response
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'edu_social_academic_ultra_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)

# Tabela de Associação: Membros dos Grupos
group_members = db.Table('group_members',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('group_id', db.Integer, db.ForeignKey('group.id'), primary_key=True)
)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(300), nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'aluno' ou 'professor'
    points = db.Column(db.Integer, default=0)
    quiz_history = db.Column(db.String(255), default='') 
    
    tasks = db.relationship('Task', backref='user', lazy=True, cascade="all, delete-orphan")
    flashcards = db.relationship('Flashcard', backref='user', lazy=True, cascade="all, delete-orphan")
    wrong_questions = db.relationship('WrongQuestion', backref='user', lazy=True, cascade="all, delete-orphan")
    essays = db.relationship('Essay', backref='user', lazy=True, cascade="all, delete-orphan")

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_name = db.Column(db.String(100))
    user_role = db.Column(db.String(20))
    tag = db.Column(db.String(20), default='DISCUSSAO')
    is_resolved = db.Column(db.Boolean, default=False)
    group_id = db.Column(db.Integer, db.ForeignKey('group.id'), nullable=True)
    comments = db.relationship('Comment', backref='post', lazy=True, cascade="all, delete-orphan")

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    user_name = db.Column(db.String(100))
    user_role = db.Column(db.String(20))

class Group(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    created_by = db.Column(db.String(100))
    status = db.Column(db.String(20), default='publico') # 'publico' ou 'privado'
    members = db.relationship('User', secondary=group_members, backref=db.backref('my_groups', lazy='dynamic'))
    posts = db.relationship('Post', backref='group', lazy=True, cascade="all, delete-orphan")
    
    wikis = db.relationship('WikiSummary', backref='group', lazy=True, cascade="all, delete-orphan")
    kanbans = db.relationship('KanbanCard', backref='group', lazy=True, cascade="all, delete-orphan")

class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(50), default='Geral')
    created_by = db.Column(db.String(100))
    questions = db.relationship('Question', backref='quiz', lazy=True, cascade="all, delete-orphan")

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    enunciado = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(100), nullable=False)
    option_b = db.Column(db.String(100), nullable=False)
    correct_option = db.Column(db.String(1), nullable=False)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    due_date = db.Column(db.String(20))
    is_completed = db.Column(db.Boolean, default=False)

class Flashcard(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    front = db.Column(db.String(255), nullable=False)
    back = db.Column(db.Text, nullable=False)
    subject = db.Column(db.String(50), default='Geral')

class WrongQuestion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    enunciado = db.Column(db.Text, nullable=False)
    subject = db.Column(db.String(50))
    correct_answer = db.Column(db.Text)

class WikiSummary(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('group.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author_name = db.Column(db.String(100))
    votes = db.Column(db.Integer, default=0)

class KanbanCard(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('group.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    assigned_to = db.Column(db.String(100))
    column = db.Column(db.String(20), default='todo')

class Essay(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    text_content = db.Column(db.Text, nullable=False)
    score = db.Column(db.Integer, default=-1)
    feedback = db.Column(db.Text, default='')

class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())

    sender = db.relationship('User', foreign_keys=[sender_id])
    receiver = db.relationship('User', foreign_keys=[receiver_id])

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        if User.query.filter_by(email=email).first():
            return "Este e-mail já está cadastrado."
        new_user = User(name=name, email=email, password=generate_password_hash(password), role=role)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['user_role'] = user.role
            return redirect(url_for('dashboard'))
        return "Credenciais inválidas."
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    probability = 50 
    status_msg = "Realize mais simulados para ativar a análise preditiva."
    
    if user.quiz_history:
        scores = [int(x) for x in user.quiz_history.split(',') if x]
        if scores:
            avg = sum(scores) / len(scores)
            probability = min(100, max(10, int(avg * 10)))
            if probability >= 70:
                status_msg = f"Tendência Excelente! Aprovação estimada: {probability}%."
            else:
                status_msg = f"Atenção! Probabilidade de aprovação: {probability}%. Revise o Banco de Erros!"

    user_tasks = Task.query.filter_by(user_id=user.id).order_by(Task.id.desc()).all()
    posts = Post.query.filter_by(group_id=None).order_by(Post.id.desc()).all()
    ranking_users = User.query.order_by(User.points.desc()).limit(5).all()
    return render_template('dashboard.html', name=session['user_name'], role=session['user_role'], posts=posts, ranking=ranking_users, probability=probability, status_msg=status_msg, tasks=user_tasks)

@app.route('/create_post', methods=['POST'])
def create_post():
    if 'user_id' not in session: return redirect(url_for('login'))
    content = request.form.get('content')
    if content:
        new_post = Post(content=content, user_name=session['user_name'], user_role=session['user_role'], tag='DISCUSSAO', group_id=None)
        db.session.add(new_post)
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/chat', methods=['GET'])
def chat():
    if 'user_id' not in session: return redirect(url_for('login'))
    current_user_id = session['user_id']
    users = User.query.filter(User.id != current_user_id).all()
    
    selected_user_id = request.args.get('user_id', type=int)
    selected_user = None
    messages = []
    
    if selected_user_id:
        selected_user = User.query.get(selected_user_id)
        if selected_user:
            messages = ChatMessage.query.filter(
                ((ChatMessage.sender_id == current_user_id) & (ChatMessage.receiver_id == selected_user_id)) |
                ((ChatMessage.sender_id == selected_user_id) & (ChatMessage.receiver_id == current_user_id))
            ).order_by(ChatMessage.timestamp.asc()).all()
            
    return render_template('chat.html', name=session['user_name'], role=session['user_role'], users=users, selected_user=selected_user, messages=messages)

@app.route('/chat/send', methods=['POST'])
def chat_send():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    sender_id = session['user_id']
    receiver_id = request.form.get('receiver_id', type=int)
    content = request.form.get('content')
    
    if receiver_id and content:
        msg = ChatMessage(sender_id=sender_id, receiver_id=receiver_id, content=content)
        db.session.add(msg)
        db.session.commit()
        return jsonify({'success': True})
    return jsonify({'error': 'Invalid data'}), 400

@app.route('/chat/messages/<int:user_id>', methods=['GET'])
def chat_messages(user_id):
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    current_user_id = session['user_id']
    
    messages = ChatMessage.query.filter(
        ((ChatMessage.sender_id == current_user_id) & (ChatMessage.receiver_id == user_id)) |
        ((ChatMessage.sender_id == user_id) & (ChatMessage.receiver_id == current_user_id))
    ).order_by(ChatMessage.timestamp.asc()).all()
    
    msg_list = [{
        'sender_id': m.sender_id,
        'sender_name': m.sender.name,
        'content': m.content,
        'timestamp': m.timestamp.strftime('%H:%M')
    } for m in messages]
    
    return jsonify({'messages': msg_list})

@app.route('/export/academic-report')
def export_report():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    
    tasks = Task.query.filter_by(user_id=user.id).all()
    wrong = WrongQuestion.query.filter_by(user_id=user.id).all()
    essays = Essay.query.filter_by(user_id=user.id).all()
    
    report = f"=========================================\n"
    report += f"     RELATÓRIO ACADÊMICO - EDU.SOCIAL    \n"
    report += f"=========================================\n\n"
    report += f"Estudante: {user.name}\n"
    report += f"Cargo/Função: {user.role.upper()}\n"
    report += f"Pontuação Acumulada: {user.points} XP\n"
    report += f"Histórico de Notas Recentes: {user.quiz_history if user.quiz_history else 'Nenhum simulado feito'}\n\n"
    
    report += f"-----------------------------------------\n"
    report += f"📋 CRONOGRAMA / METAS DE ESTUDO PLANNER\n"
    report += f"-----------------------------------------\n"
    for t in tasks:
        status = "CONCLUÍDO" if t.is_completed else "PENDENTE"
        report += f"[{status}] {t.title}\n"
    if not tasks: report += "Nenhuma meta lançada no planejador.\n"
        
    report += f"\n-----------------------------------------\n"
    report += f"❌ DETALHAMENTO DO BANCO DE ERROS AUTO\n"
    report += f"-----------------------------------------\n"
    for w in wrong:
        report += f"Matéria: {w.subject}\nQuestão: {w.enunciado}\nGabarito de Correção: {w.correct_answer}\n\n"
    if not wrong: report += "Parabéns! Nenhum erro catalogado no sistema.\n"
        
    report += f"\n-----------------------------------------\n"
    report += f"📝 ANÁLISE DE REDAÇÕES SUBMETIDAS\n"
    report += f"-----------------------------------------\n"
    for e in essays:
        score_text = f"{e.score}/1000" if e.score != -1 else "Aguardando Correção"
        report += f"Tema: {e.title}\nNota obtida: {score_text}\nFeedback: {e.feedback if e.feedback else 'Sem comentários'}\n\n"
    
    response = make_response(report)
    response.headers["Content-Disposition"] = f"attachment; filename=relatorio_academico_{user.id}.txt"
    response.headers["Content-Type"] = "text/plain; charset=utf-8"
    return response

@app.route('/task/add', methods=['POST'])
def add_task():
    if 'user_id' not in session: return redirect(url_for('login'))
    title = request.form.get('title')
    due_date = request.form.get('due_date')
    if title:
        new_task = Task(user_id=session['user_id'], title=title, due_date=due_date)
        db.session.add(new_task)
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/task/toggle/<int:task_id>')
def toggle_task(task_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    task = Task.query.get_or_404(task_id)
    if task.user_id == session['user_id']:
        task.is_completed = not task.is_completed
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/task/delete/<int:task_id>')
def delete_task(task_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    task = Task.query.get_or_404(task_id)
    if task.user_id == session['user_id']:
        db.session.delete(task)
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/flashcards', methods=['GET', 'POST'])
def flashcards():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if request.method == 'POST':
        front = request.form.get('front')
        back = request.form.get('back')
        subject = request.form.get('subject', 'Geral')
        if front and back:
            new_card = Flashcard(user_id=user.id, front=front, back=back, subject=subject)
            db.session.add(new_card)
            db.session.commit()
            return redirect(url_for('flashcards'))
    all_cards = Flashcard.query.filter_by(user_id=user.id).order_by(Flashcard.id.desc()).all()
    return render_template('flashcards.html', name=session['user_name'], role=session['user_role'], cards=all_cards)

@app.route('/flashcard/delete/<int:card_id>')
def delete_flashcard(card_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    card = Flashcard.query.get_or_404(card_id)
    if card.user_id == session['user_id']:
        db.session.delete(card)
        db.session.commit()
    return redirect(url_for('flashcards'))

@app.route('/banco-de-erros')
def error_bank():
    if 'user_id' not in session: return redirect(url_for('login'))
    errors = WrongQuestion.query.filter_by(user_id=session['user_id']).order_by(WrongQuestion.id.desc()).all()
    return render_template('error_bank.html', name=session['user_name'], role=session['user_role'], errors=errors)

@app.route('/banco-de-erros/delete/<int:error_id>')
def delete_error(error_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    error_item = WrongQuestion.query.get_or_404(error_id)
    if error_item.user_id == session['user_id']:
        db.session.delete(error_item)
        db.session.commit()
    return redirect(url_for('error_bank'))

@app.route('/redacoes', methods=['GET', 'POST'])
def essays():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if request.method == 'POST' and session['user_role'] == 'aluno':
        title = request.form.get('title')
        content = request.form.get('text_content')
        if title and content:
            new_essay = Essay(user_id=user.id, title=title, text_content=content)
            db.session.add(new_essay)
            db.session.commit()
            return redirect(url_for('essays'))
    if session['user_role'] == 'professor':
        all_essays = Essay.query.order_by(Essay.score.asc()).all()
    else:
        all_essays = Essay.query.filter_by(user_id=user.id).order_by(Essay.id.desc()).all()
    return render_template('essays.html', name=session['user_name'], role=session['user_role'], essays=all_essays)

@app.route('/redacoes/grade/<int:essay_id>', methods=['POST'])
def grade_essay(essay_id):
    if 'user_id' not in session or session['user_role'] != 'professor': return "Acesso negado."
    essay = Essay.query.get_or_404(essay_id)
    essay.score = int(request.form.get('score', 0))
    essay.feedback = request.form.get('feedback', '')
    db.session.commit()
    return redirect(url_for('essays'))

@app.route('/groups', methods=['GET', 'POST'])
def groups():
    if 'user_id' not in session: return redirect(url_for('login'))
    user_atual = User.query.get(session['user_id'])
    if request.method == 'POST':
        g_name = request.form.get('group_name')
        g_desc = request.form.get('group_description')
        g_status = request.form.get('group_status')
        if g_name:
            new_group = Group(name=g_name, description=g_desc, status=g_status, created_by=session['user_name'])
            new_group.members.append(user_atual)
            db.session.add(new_group)
            db.session.commit()
            return redirect(url_for('groups'))
    search_query = request.args.get('search')
    all_groups = Group.query.filter(Group.name.contains(search_query) | Group.description.contains(search_query)).all() if search_query else Group.query.order_by(Group.id.desc()).all()
    return render_template('groups.html', name=session['user_name'], role=session['user_role'], groups=all_groups, user_atual=user_atual, search_query=search_query)

@app.route('/join_group/<int:group_id>')
def join_group(group_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    group = Group.query.get_or_404(group_id)
    
    # CRUCIAL: Se o grupo for privado, barra a entrada direta
    if group.status == 'privado':
        return "<script>alert('Esta sala é privada! Você precisa ser convidado por um membro do grupo para entrar.'); window.location.href='/groups';</script>"
        
    user = User.query.get(session['user_id'])
    if user not in group.members:
        group.members.append(user)
        db.session.commit()
    return redirect(url_for('group_detail', group_id=group.id))

@app.route('/group/<int:group_id>', methods=['GET', 'POST'])
def group_detail(group_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    group = Group.query.get_or_404(group_id)
    user_atual = User.query.get(session['user_id'])
    if user_atual not in group.members and session['user_role'] != 'professor': return "Acesso negado.", 403

    if request.method == 'POST':
        content = request.form.get('content')
        tag = request.form.get('tag', 'DISCUSSAO')
        if content:
            new_post = Post(content=content, user_name=session['user_name'], user_role=session['user_role'], tag=tag, group_id=group.id)
            db.session.add(new_post)
            db.session.commit()
            return redirect(url_for('group_detail', group_id=group.id))

    filter_tag = request.args.get('filter_tag')
    group_posts = Post.query.filter_by(group_id=group.id, tag=filter_tag).order_by(Post.id.desc()).all() if filter_tag else Post.query.filter_by(group_id=group.id).order_by(Post.id.desc()).all()
    group_wikis = WikiSummary.query.filter_by(group_id=group.id).order_by(WikiSummary.votes.desc()).all()
    kanban_todo = KanbanCard.query.filter_by(group_id=group.id, column='todo').all()
    kanban_doing = KanbanCard.query.filter_by(group_id=group.id, column='doing').all()
    kanban_done = KanbanCard.query.filter_by(group_id=group.id, column='done').all()

    return render_template('group_detail.html', name=session['user_name'], role=session['user_role'], group=group, posts=group_posts, filter_tag=filter_tag, wikis=group_wikis, todo=kanban_todo, doing=kanban_doing, done=kanban_done, all_users=User.query.all())

@app.route('/group/<int:group_id>/add_member', methods=['POST'])
def group_add_member(group_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    group = Group.query.get_or_404(group_id)
    user_atual = User.query.get(session['user_id'])
    if user_atual not in group.members and session['user_role'] != 'professor':
        return "Acesso negado.", 403
        
    user_to_add_id = request.form.get('user_to_add_id', type=int)
    if user_to_add_id:
        user_to_add = User.query.get(user_to_add_id)
        if user_to_add and user_to_add not in group.members:
            group.members.append(user_to_add)
            db.session.commit()
    return redirect(url_for('group_detail', group_id=group.id))

@app.route('/group/<int:group_id>/wiki/add', methods=['POST'])
def add_wiki(group_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    title = request.form.get('title')
    content = request.form.get('content')
    if title and content:
        new_wiki = WikiSummary(group_id=group_id, title=title, content=content, author_name=session['user_name'])
        db.session.add(new_wiki)
        db.session.commit()
    return redirect(url_for('group_detail', group_id=group_id))

@app.route('/group/wiki/vote/<int:wiki_id>')
def vote_wiki(wiki_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    wiki = WikiSummary.query.get_or_404(wiki_id)
    wiki.votes += 1
    db.session.commit()
    return redirect(url_for('group_detail', group_id=wiki.group_id))

@app.route('/group/<int:group_id>/kanban/add', methods=['POST'])
def add_kanban(group_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    title = request.form.get('title')
    assigned = request.form.get('assigned_to')
    if title:
        new_card = KanbanCard(group_id=group_id, title=title, assigned_to=assigned, column='todo')
        db.session.add(new_card)
        db.session.commit()
    return redirect(url_for('group_detail', group_id=group_id))

@app.route('/group/kanban/move/<int:card_id>/<string:next_col>')
def move_kanban(card_id, next_col):
    if 'user_id' not in session: return redirect(url_for('login'))
    card = KanbanCard.query.get_or_404(card_id)
    if next_col in ['todo', 'doing', 'done']:
        card.column = next_col
        db.session.commit()
    return redirect(url_for('group_detail', group_id=card.group_id))

@app.route('/post/<int:post_id>/comment', methods=['POST'])
def add_comment(post_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    post = Post.query.get_or_404(post_id)
    content = request.form.get('content')
    if content:
        new_comment = Comment(post_id=post.id, content=content, user_name=session['user_name'], user_role=session['user_role'])
        db.session.add(new_comment)
        db.session.commit()
    return redirect(url_for('group_detail', group_id=post.group_id))

@app.route('/post/<int:post_id>/resolve')
def resolve_post(post_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    post = Post.query.get_or_404(post_id)
    post.is_resolved = True
    db.session.commit()
    return redirect(url_for('group_detail', group_id=post.group_id))

@app.route('/quizzes', methods=['GET', 'POST'])
def quizzes():
    if 'user_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST' and session['user_role'] == 'professor':
        title = request.form.get('title')
        subject = request.form.get('subject', 'Geral')
        if title:
            new_quiz = Quiz(title=title, subject=subject, created_by=session['user_name'])
            db.session.add(new_quiz)
            db.session.commit()
            idx = 1
            while f'enunciado_{idx}' in request.form:
                enu = request.form.get(f'enunciado_{idx}')
                op_a = request.form.get(f'option_a_{idx}')
                op_b = request.form.get(f'option_b_{idx}')
                corr = request.form.get(f'correct_option_{idx}')
                if enu:
                    q = Question(quiz_id=new_quiz.id, enunciado=enu, option_a=op_a, option_b=op_b, correct_option=corr)
                    db.session.add(q)
                idx += 1
            db.session.commit()
            return redirect(url_for('quizzes'))
    search_query = request.args.get('search')
    all_quizzes = Quiz.query.filter(Quiz.title.contains(search_query) | Quiz.subject.contains(search_query)).all() if search_query else Quiz.query.order_by(Quiz.id.desc()).all()
    return render_template('quizzes.html', name=session['user_name'], role=session['user_role'], quizzes=all_quizzes, search_query=search_query)

@app.route('/submit_quiz/<int:quiz_id>', methods=['POST'])
def submit_quiz(quiz_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    quiz = Quiz.query.get_or_404(quiz_id)
    user = User.query.get(session['user_id'])
    acertos = 0
    total = len(quiz.questions)
    
    for q in quiz.questions:
        resposta_aluno = request.form.get(f'question_{q.id}')
        if resposta_aluno == q.correct_option:
            acertos += 1
        else:
            gabarito_texto = q.option_a if q.correct_option == 'A' else q.option_b
            errada = WrongQuestion(user_id=user.id, enunciado=q.enunciado, subject=quiz.subject, correct_answer=gabarito_texto)
            db.session.add(errada)
            
    nota_final = (acertos / total) * 10 if total > 0 else 0
    user.quiz_history = f"{user.quiz_history},{int(nota_final)}" if user.quiz_history else f"{int(nota_final)}"
    if session['user_role'] == 'aluno': user.points += (acertos * 10)
    db.session.commit()
    return f"<script>alert('Você acertou {acertos}/{total}. Nota: {nota_final:.1f}/10. Erros foram catalogados no seu Banco de Erros!'); window.location.href='{url_for('quizzes')}';</script>"

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=9000, debug=True)
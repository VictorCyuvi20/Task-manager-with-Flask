from flask import Flask, render_template, request, redirect, url_for,  send_from_directory
from flask_sqlalchemy import SQLAlchemy
import os
from werkzeug.utils import secure_filename

# Criação da aplicação Flask
app = Flask(__name__)

# Configuração de upload
UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
ALLOWED_EXTENSIONS = {'pdf'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///task.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Garante que a pasta para uploads exista
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Função para verificar se o arquivo é um PDF
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Modelo de Tarefa
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    pdf_file = db.Column(db.String(200), nullable=True)  # Adicionando campo para o arquivo PDF

# Rota principal para listar as tarefas
@app.route('/')
def index():
    tasks = Task.query.all()
    return render_template('index.html', tasks=tasks)

# Rota para adicionar uma nova tarefa
@app.route('/add', methods=['GET', 'POST'])
def add_task():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        pdf_file = None

        # Se o usuário enviar um arquivo
        if 'pdf' in request.files:
            file = request.files['pdf']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                pdf_file = filename

        # Criando a tarefa no banco de dados
        new_task = Task(title=title, description=description, pdf_file=pdf_file)
        db.session.add(new_task)
        db.session.commit()
        return redirect(url_for('index'))

    return render_template('add_task.html')

# Rota para ver detalhes de uma tarefa
@app.route('/task/<int:id>')
def task_detail(id):
    task = Task.query.get_or_404(id)
    return render_template('task_detail.html', task=task)

# Rota para excluir uma tarefa
@app.route('/delete/<int:id>')
def delete_task(id):
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('index'))

# Rota para marcar a tarefa como concluída
@app.route('/complete/<int:id>')
def complete_task(id):
    task = Task.query.get_or_404(id)
    task.completed = True
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Inicia o banco de dados
if __name__ == '__main__':
    with app.app_context(): 
        db.create_all()
    app.run(debug=True)

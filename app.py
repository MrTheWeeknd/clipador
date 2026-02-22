from flask import Flask, render_template, request, send_file
import os
import subprocess
import zipfile

app = Flask(__name__)
PASTA_UPLOAD = 'uploads'
PASTA_CORTES = 'cortes'

os.makedirs(PASTA_UPLOAD, exist_ok=True)
os.makedirs(PASTA_CORTES, exist_ok=True)

def tempo_para_segundos(tempo_str):
    try:
        h, m, s = map(int, tempo_str.strip().split(':'))
        return h * 3600 + m * 60 + s
    except ValueError:
        return None 

@app.route('/')
def index():
    return render_template('index.html', erro=None)

@app.route('/marcar')
def marcar():
    return render_template('marcar.html')

@app.route('/sortear')
def sortear():
    return render_template('sortear.html')

@app.route('/processar', methods=['POST'])
def processar():
    if 'arquivo_txt' not in request.files or 'arquivo_video' not in request.files:
        return render_template('index.html', erro="Faltam arquivos no formulario.")
    
    txt_file = request.files['arquivo_txt']
    video_file = request.files['arquivo_video']

    if txt_file.filename == '' or video_file.filename == '':
        return render_template('index.html', erro="Voce precisa selecionar os dois arquivos.")

    if not txt_file.filename.endswith('.txt'):
        return render_template('index.html', erro="O arquivo de lances deve ser no formato .txt")
    
    if not video_file.filename.endswith('.mp4'):
        return render_template('index.html', erro="O video deve ser no formato .mp4")

    caminho_txt = os.path.join(PASTA_UPLOAD, 'lances.txt')
    caminho_video = os.path.join(PASTA_UPLOAD, 'jogo.mp4')
    
    txt_file.save(caminho_txt)
    video_file.save(caminho_video)

    arquivos_gerados = []
    with open(caminho_txt, 'r') as f:
        linhas = f.readlines()

    for index, linha in enumerate(linhas):
        tempo_str = linha.strip()
        if not tempo_str: 
            continue
            
        segundos = tempo_para_segundos(tempo_str)
        if segundos is None:
            continue
            
        inicio = max(0, segundos - 15)
        nome_saida = os.path.join(PASTA_CORTES, f"lance_{index+1}.mp4")
        
        comando = [
            "ffmpeg", "-y", "-ss", str(inicio), "-i", caminho_video, 
            "-t", "20", "-c", "copy", nome_saida
        ]
        subprocess.run(comando, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        if os.path.exists(nome_saida):
            arquivos_gerados.append(nome_saida)

    if len(arquivos_gerados) == 0:
        return render_template('index.html', erro="Nenhum corte pode ser gerado. Verifique o arquivo de texto.")

    caminho_zip = os.path.join(PASTA_UPLOAD, 'seus_highlights.zip')
    with zipfile.ZipFile(caminho_zip, 'w') as zipf:
        for arquivo in arquivos_gerados:
            zipf.write(arquivo, os.path.basename(arquivo))

    return send_file(caminho_zip, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0') # Adicionado host='0.0.0.0' para facilitar o teste no celular via Wi-Fi
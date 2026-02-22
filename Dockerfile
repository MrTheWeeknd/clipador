# Usa uma versão leve do Linux com Python já instalado
FROM python:3.10-slim

# Atualiza o Linux e instala o FFmpeg
RUN apt-get update && \
    apt-get install -y ffmpeg && \
    rm -rf /var/lib/apt/lists/*

# Define a pasta de trabalho dentro do servidor
WORKDIR /app

# Copia o arquivo de requisitos e instala
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia todo o resto do seu código para o servidor
COPY . .

# Expõe a porta que o Render vai usar
ENV PORT=10000
EXPOSE $PORT

# Roda a aplicação usando o gunicorn
CMD gunicorn --bind 0.0.0.0:$PORT app:app
<div align="center">

# 💀 PIXEL2ASCII

**Transforme imagens, GIFs e vídeos em arte ASCII diretamente no terminal.**

Python · Cython/C · OpenCV/C++ · NumPy  
Android (Termux) · Linux · Windows

</div>

---

## Demonstrações

### Menu com caveira animada

<p align="center">
  <img src="assets/previews/menu-skull.gif" alt="Menu do PIXEL2ASCII com caveira ASCII animada" width="480">
</p>

<p align="center"><a href="assets/previews/menu-skull.mp4">Ver demonstração em MP4</a></p>

### Prévia animada convertida para ASCII

<p align="center">
  <img src="assets/previews/animated-ascii.gif" alt="Prévia animada convertida em arte ASCII colorida no terminal" width="480">
</p>

<p align="center"><a href="assets/previews/animated-ascii.mp4">Ver demonstração em MP4</a></p>

---

## Recursos

- Converte imagens, GIFs e vídeos em arte ASCII.
- Exporta imagens em TXT/PNG, animações em GIF e vídeos em MP4.
- Modos preto e branco, cores originais e verde Matrix.
- Prévia de GIFs e vídeos em loop no terminal; ENTER ou Q encerra.
- Menu com caveira animada e suporte a GIF personalizado em `assets/skull.gif`.
- Ajustes de largura, conjunto de caracteres e FPS.
- Fallback automático para NumPy/Python quando os aceleradores nativos não estão disponíveis.

## Tecnologias

| Tecnologia | Função |
|---|---|
| Python | Aplicação, interface e fluxo de conversão |
| Cython e C | Núcleo nativo para mapear pixels em caracteres |
| OpenCV / C++ | Redimensionamento acelerado de imagens e quadros |
| NumPy | Processamento vetorizado e alternativa ao núcleo nativo |
| Pillow | Leitura, transformação e exportação de imagens |
| FFmpeg / FFprobe | Extração de quadros e geração de vídeos |
| ANSI 256 cores | Renderização colorida no terminal |

## Requisitos

- Python 3.10 ou superior.
- Pillow e NumPy.
- FFmpeg e FFprobe para vídeos.
- Compilador C para compilar o núcleo Cython.
- OpenCV opcional para redimensionamento acelerado em C++.

## Instalação

### Android — Termux

> **Importante:** instale e execute o projeto dentro da área privada do Termux (`$HOME`). O Android pode bloquear o carregamento de bibliotecas nativas `.so` em `Downloads` ou `/storage/emulated/0`.

```bash
pkg update && pkg upgrade -y
pkg install python python-numpy python-pillow ffmpeg unzip clang make -y
termux-setup-storage

mkdir -p "$HOME/projects"
unzip "$HOME/storage/downloads/PIXEL2ASCII-v1.2.0.zip" -d "$HOME/projects"
cd "$HOME/projects/PIXEL2ASCII"

python -m pip install setuptools wheel
python -m pip install -r requirements.txt
export CC=clang
python -m pip install -e . --no-build-isolation
```

OpenCV é opcional. Instale-o conforme a disponibilidade no repositório do seu Termux. Depois confira os aceleradores e inicie:

```bash
python -c "from pixel2ascii.converter import backend_description; print(backend_description())"
python main.py
```

### Linux

Em Debian/Ubuntu:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip python3-dev build-essential ffmpeg
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install opencv-python-headless  # opcional
python -m pip install -e .
python main.py
```

### Windows

Instale Python 3.10+, FFmpeg (incluindo ffprobe) e Microsoft C++ Build Tools para compilar a extensão nativa. No PowerShell, na pasta do projeto:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m pip install opencv-python-headless  # opcional
py -m pip install -e .
py main.py
```

## Como usar

1. Execute `python main.py`.
2. Escolha imagem, GIF, vídeo ou detecção automática.
3. Informe o caminho do arquivo.
4. Escolha preto e branco, colorido ou Matrix.
5. Ajuste caracteres, largura e, para vídeo, FPS.
6. Escolha a pasta de saída (padrão: `exports/`).
7. Abra a prévia no terminal, quando desejar.

## Desempenho

O projeto combina redimensionamento OpenCV/C++ (quando disponível) com o núcleo C gerado pelo Cython. O modo de compatibilidade usa NumPy/Python.

Em um microbenchmark de desenvolvimento, uma imagem de 1920×1080 convertida para 120 colunas levou cerca de 9,65 ms por quadro com OpenCV Lanczos4 + Cython/C, contra 24,21 ms com Pillow Lanczos + NumPy naquele computador. É uma medição específica de desenvolvimento, não uma promessa de FPS em celulares.

## Testes

```bash
python -m unittest discover -s tests -v
```

## Licença e uso

Uso pessoal e educacional. Bibliotecas e ferramentas externas mantêm seus próprios termos e licenças.

---

<div align="center">

**PIXEL2ASCII v1.2.0**  
Desenvolvido por **Henrique Oliveira dos Santos**.

</div>

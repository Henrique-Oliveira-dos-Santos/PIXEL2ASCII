<!-- PIXEL2ASCII README -->
<div align="center">

# PIXEL2ASCII

### Imagens, GIFs e vídeos transformados em arte ASCII — direto no terminal.

<p>
  <img src="https://img.shields.io/badge/versão-1.2.0-20C878?style=for-the-badge" alt="Versão 1.2.0">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Plataformas-Windows%20%7C%20Linux%20%7C%20Termux-263238?style=for-the-badge" alt="Windows, Linux e Termux">
</p>

**Python · Cython/C · OpenCV/C++ · NumPy · Pillow · FFmpeg**

[Recursos](#-recursos) · [Demonstrações](#-demonstrações) · [Instalação](#-instalação) · [Como usar](#-como-usar) · [Testes](#-testes)

</div>

---

## ✨ Sobre o projeto

O **PIXEL2ASCII** converte imagens estáticas, GIFs e vídeos em composições feitas com caracteres. A aplicação tem uma interface interativa no terminal, opções de aparência e prévias animadas.

Foi desenvolvido para funcionar em **Windows, Linux e Android por meio do Termux**. O processamento utiliza Python e pode aproveitar componentes nativos em C/C++ para acelerar algumas etapas.

## 🚀 Recursos

- 🖼️ Conversão de imagens para ASCII e exportação em TXT/PNG.
- 🎞️ Conversão de GIFs com preservação da animação.
- 🎥 Conversão de vídeos e exportação em TXT/PNG/MP4.
- 🎨 Modos preto e branco, colorido e verde Matrix.
- 🔠 Conjuntos de caracteres, largura de saída e FPS configuráveis.
- ▶️ Prévia animada de GIFs e vídeos diretamente no terminal.
- 💀 Menu com caveira ASCII animada e suporte a GIF personalizado em `assets/skull.gif`.
- ⚡ Núcleo C/Cython e redimensionamento OpenCV/C++ opcionais.
- 🔁 Alternativas em Python/NumPy quando os aceleradores nativos não estão disponíveis.

## 🎬 Demonstrações

### Menu com caveira animada

<p align="center">
  <img src="assets/previews/menu-skull.gif" alt="Menu interativo com caveira ASCII animada" width="520">
</p>
<p align="center"><a href="assets/previews/menu-skull.mp4">Assistir à demonstração em MP4</a></p>

### Prévia de mídia convertida para ASCII

<p align="center">
  <img src="assets/previews/animated-ascii.gif" alt="Animação convertida para arte ASCII colorida no terminal" width="520">
</p>
<p align="center"><a href="assets/previews/animated-ascii.mp4">Assistir à demonstração em MP4</a></p>

## 🧰 Tecnologias

| Tecnologia | Utilização |
|---|---|
| Python | Aplicação, interface e fluxo de conversão |
| Cython / C | Núcleo nativo para mapear pixels em caracteres |
| OpenCV / C++ | Redimensionamento acelerado de imagens e quadros |
| NumPy | Processamento vetorizado e alternativa de compatibilidade |
| Pillow | Leitura, transformação e exportação de imagens |
| FFmpeg / FFprobe | Extração de quadros e geração de vídeos |
| ANSI 256 cores | Renderização colorida no terminal |

> **Nota:** OpenCV e o núcleo C/Cython são aceleradores opcionais. O programa mantém um modo de compatibilidade com Pillow e NumPy.

## 📋 Requisitos

- Python **3.10 ou superior**.
- Git (ou o arquivo ZIP do projeto).
- FFmpeg e FFprobe para trabalhar com vídeos.
- Compilador C para compilar o núcleo C/Cython.
- OpenCV é opcional.

---

# 📦 Instalação

Escolha o sistema operacional e siga os passos. Os comandos abaixo partem de uma instalação limpa.

## 🪟 Windows 10/11

### 1. Instale os programas necessários

- **Python 3.10+:** https://www.python.org/downloads/
  - Durante a instalação, marque **Add Python to PATH**.
- **FFmpeg:** https://ffmpeg.org/download.html
  - Instale uma distribuição para Windows e adicione a pasta `bin` do FFmpeg ao `PATH`.
- **Git:** https://git-scm.com/download/win
- **Microsoft C++ Build Tools:** https://visualstudio.microsoft.com/visual-cpp-build-tools/
  - Para compilar o núcleo nativo, selecione as ferramentas de desenvolvimento C++.

Feche e abra novamente o terminal depois de alterar o PATH. Confira:

```powershell
py --version
git --version
ffmpeg -version
ffprobe -version
```

### 2. Baixe o projeto

**Opção A — Git:**

```powershell
git clone https://github.com/Henrique-Oliveira-dos-Santos/PIXEL2ASCII.git
cd PIXEL2ASCII
```

**Opção B — ZIP:** abra o repositório no GitHub, clique em **Code → Download ZIP**, extraia o arquivo e abra o PowerShell dentro da pasta `PIXEL2ASCII`.

### 3. Crie o ambiente e instale as dependências

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip setuptools wheel
py -m pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente, use esta alternativa apenas na sessão atual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

### 4. Instale os componentes opcionais e inicie

```powershell
py -m pip install opencv-python-headless
py -m pip install -e .
py main.py
```

O OpenCV é opcional. Se preferir não instalá-lo, basta executar a instalação editável e iniciar o programa:

```powershell
py -m pip install -e .
py main.py
```

## 🐧 Linux

Os comandos abaixo são para **Debian, Ubuntu e derivados**.

### 1. Instale as dependências do sistema

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip python3-dev build-essential ffmpeg
```

Confira:

```bash
python3 --version
git --version
ffmpeg -version
ffprobe -version
```

### 2. Baixe o projeto

**Opção A — Git:**

```bash
git clone https://github.com/Henrique-Oliveira-dos-Santos/PIXEL2ASCII.git
cd PIXEL2ASCII
```

**Opção B — ZIP:** baixe o ZIP pelo botão **Code → Download ZIP** no GitHub, extraia e entre na pasta do projeto.

### 3. Crie o ambiente virtual e instale

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

### 4. Instale os aceleradores opcionais e execute

```bash
python -m pip install opencv-python-headless
python -m pip install -e .
python main.py
```

Para executar sem OpenCV, pule a primeira linha. O modo de compatibilidade continuará disponível.

## 📱 Android — Termux

> **Importante:** compile e execute o projeto dentro da área privada do Termux (`$HOME`). Não compile a extensão nativa `.so` diretamente em `/storage/emulated/0` ou em `Downloads`: o Android pode impedir o carregamento de bibliotecas nativas nesse armazenamento compartilhado.

### 1. Prepare o Termux

Use uma versão atualizada do Termux. Abra o aplicativo e execute:

```bash
pkg update && pkg upgrade -y
pkg install -y git python python-numpy python-pillow ffmpeg clang make binutils
termux-setup-storage
```

Quando o Android pedir permissão para acessar arquivos, permita.

### 2. Baixe o projeto

**Opção A — Git (recomendada):**

```bash
mkdir -p "$HOME/projects"
cd "$HOME/projects"
git clone https://github.com/Henrique-Oliveira-dos-Santos/PIXEL2ASCII.git
cd PIXEL2ASCII
```

**Opção B — ZIP:**

Baixe o ZIP do repositório pelo GitHub e deixe-o na pasta Downloads. Depois, no Termux:

```bash
mkdir -p "$HOME/projects"
unzip "$HOME/storage/downloads/PIXEL2ASCII-main.zip" -d "$HOME/projects"
cd "$HOME/projects/PIXEL2ASCII-main"
```

Se o nome do ZIP ou da pasta extraída for diferente, ajuste o caminho do comando.

### 3. Instale as dependências Python

```bash
python -m pip install --upgrade setuptools wheel
python -m pip install -r requirements.txt
```

### 4. Compile o núcleo nativo

```bash
export CC=clang
python -m pip install -e . --no-build-isolation
```

Se a compilação nativa falhar, o programa ainda pode funcionar pelo modo de compatibilidade com Python/NumPy.

### 5. (Opcional) Instale OpenCV/C++

O OpenCV é opcional e pode exigir o repositório X11 do Termux:

```bash
pkg install -y x11-repo
pkg update
pkg install -y opencv opencv-python
python -c "import cv2; print(cv2.__version__)"
```

Se o pacote não estiver disponível para a sua instalação do Termux, pule esta etapa.

### 6. Inicie o PIXEL2ASCII

```bash
python -c "from pixel2ascii.converter import backend_description; print(backend_description())"
python main.py
```

Para abrir novamente depois:

```bash
cd "$HOME/projects/PIXEL2ASCII"
python main.py
```

---

## 🎮 Como usar

1. Inicie o programa com `python main.py`.
2. Escolha imagem, GIF, vídeo ou detecção automática.
3. Informe o caminho do arquivo ou da pasta.
4. Selecione o modo preto e branco, colorido ou Matrix.
5. Escolha o conjunto de caracteres e a largura da arte.
6. Para vídeos, configure o FPS (padrão 30; máximo 60).
7. Escolha a pasta de saída ou pressione **ENTER** para usar `exports/`.
8. Ao terminar, escolha se deseja reproduzir a prévia animada no terminal.

Por padrão, os arquivos gerados ficam na pasta `exports/`.

## 💀 Caveira personalizada

Coloque um GIF com a animação desejada neste caminho:

```text
assets/skull.gif
```

O programa utiliza os quadros do GIF para montar a animação ASCII do menu. Se o arquivo não existir, a caveira procedural incluída no projeto será utilizada.

## ⚡ Desempenho

O projeto combina pré-processamento em C++ (quando OpenCV está instalado) com o núcleo C gerado pelo Cython. No modo de compatibilidade, utiliza NumPy/Python.

Em um microbenchmark realizado durante o desenvolvimento, uma imagem de 1920×1080 convertida para 120 colunas levou aproximadamente **9,65 ms por quadro** com OpenCV Lanczos4 + Cython/C, contra **24,21 ms** com Pillow Lanczos + NumPy naquele computador. Isso equivale a cerca de **2,5× naquela medição específica**; o resultado varia conforme aparelho, sistema, resolução e mídia.

Em celulares, comece com largura entre 60 e 80 caracteres. A prévia animada é limitada para equilibrar fluidez e consumo de memória.

## 🧪 Testes

Com o ambiente virtual ativado, execute:

**Windows:**
```powershell
py -m unittest discover -s tests -v
```

**Linux / Termux:**
```bash
python -m unittest discover -s tests -v
```

Os testes cobrem conversão de imagens, modos de cor, compatibilidade do núcleo nativo, exportação de GIF, prévia em loop e animação da caveira.

## 🗂️ Estrutura do projeto

```text
PIXEL2ASCII/
├── .github/workflows/tests.yml
├── assets/
│   └── previews/
├── pixel2ascii/
│   ├── _fastcore.pyx
│   ├── _fastcore.c
│   ├── app.py
│   ├── converter.py
│   ├── media.py
│   └── terminal.py
├── tests/
├── exports/
├── main.py
├── setup.py
├── pyproject.toml
└── requirements.txt
```

## 📄 Licença e uso

Projeto de uso pessoal e educacional. As bibliotecas e ferramentas de terceiros utilizadas mantêm suas próprias licenças e condições de uso.

---

<div align="center">

**PIXEL2ASCII v1.2.0**

Desenvolvido por **Henrique Oliveira dos Santos**.

[Repositório no GitHub](https://github.com/Henrique-Oliveira-dos-Santos/PIXEL2ASCII)

</div>

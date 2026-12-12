<div align="center">

# 💀 PIXEL2ASCII

**Transforme imagens, GIFs e vídeos em arte ASCII diretamente no terminal.**

Python · Cython/C · OpenCV/C++ · NumPy  
Android (Termux) · Linux · Windows

</div>

---

## Demonstrações

As prévias abaixo foram recortadas das gravações feitas no Android para mostrar somente a área do terminal, sem a barra de status, o teclado ou os controles do celular.

### Menu com caveira animada

<p align="center">
  <img src="assets/previews/menu-skull.gif" alt="Menu do PIXEL2ASCII com caveira ASCII animada" width="480">
</p>

<p align="center"><a href="assets/previews/menu-skull.mp4">Ver demonstração em MP4</a></p>

### Prévia animada convertida para ASCII

<p align="center">
  <img src="assets/previews/animated-ascii.gif" alt="Prévia animada de um GIF convertido em arte ASCII colorida no terminal" width="480">
</p>

<p align="center"><a href="assets/previews/animated-ascii.mp4">Ver demonstração em MP4</a></p>

---

## O que o projeto faz

O PIXEL2ASCII converte mídias em arte formada por caracteres e permite visualizar animações diretamente no terminal.

- **Imagens:** exporta arte ASCII em TXT e imagem PNG.
- **GIFs:** preserva a animação e exporta TXT, PNG e GIF.
- **Vídeos:** gera TXT, PNG e MP4, mantendo o áudio original quando disponível.
- **Visual:** preto e branco, cores originais ou verde Matrix.
- **Personalização:** diferentes conjuntos de caracteres, conjunto personalizado, largura de saída e FPS de vídeo.
- **Prévia animada:** GIFs e vídeos são reproduzidos em loop no terminal; pressione **ENTER** ou **Q** para sair.
- **Menu animado:** caveira ASCII em movimento; também aceita um GIF personalizado em `assets/skull.gif`.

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

OpenCV e o núcleo C/Cython são aceleradores opcionais. O programa continua funcionando com Pillow e NumPy quando eles não estão disponíveis.

## Requisitos

- Python **3.10 ou superior**.
- Pillow e NumPy (instalados por `requirements.txt`).
- FFmpeg e FFprobe para conversão e prévia de vídeos.
- Compilador C para ativar o núcleo C/Cython.
- OpenCV opcional para o redimensionamento acelerado em C++.

## Instalação

### Android — Termux

> **Importante:** no Android, instale e execute o projeto dentro da área privada do Termux (`$HOME`). Não compile a extensão `.so` diretamente em `Downloads` ou `/storage/emulated/0`: o Android pode bloquear o carregamento de bibliotecas nativas nesse armazenamento compartilhado.

1. No Termux, atualize os pacotes e instale as dependências:

```bash
pkg update && pkg upgrade -y
pkg install python python-numpy python-pillow ffmpeg unzip clang make -y
termux-setup-storage
```

2. Extraia o ZIP diretamente na pasta privada do Termux:

```bash
mkdir -p "$HOME/projects"
unzip "$HOME/storage/downloads/PIXEL2ASCII-v1.2.0.zip" -d "$HOME/projects"
cd "$HOME/projects/PIXEL2ASCII"
```

3. Instale as dependências Python e compile o núcleo nativo:

```bash
python -m pip install setuptools wheel
python -m pip install -r requirements.txt
export CC=clang
python -m pip install -e . --no-build-isolation
```

4. (Opcional) Instale o OpenCV do repositório X11 do Termux para habilitar o redimensionamento C++:

```bash
pkg install x11-repo -y
pkg update
pkg install opencv opencv-python -y
python -c "import cv2; print(cv2.__version__)"
```

5. Confira os aceleradores e inicie:

```bash
python -c "from pixel2ascii.converter import backend_description; print(backend_description())"
python main.py
```

Para abrir novamente depois:

```bash
cd "$HOME/projects/PIXEL2ASCII"
python main.py
```

Se o OpenCV não estiver instalado, ele não aparecerá na descrição dos aceleradores. Se o núcleo nativo não compilar, o PIXEL2ASCII continua funcionando com NumPy/Python.

### Linux

Em Debian/Ubuntu, instale Python, compilador e FFmpeg:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip python3-dev build-essential ffmpeg
```

Na pasta do projeto:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install opencv-python-headless  # opcional
python -m pip install -e .
python main.py
```

### Windows

1. Instale Python 3.10 ou superior e marque **Add Python to PATH**.
2. Instale o FFmpeg completo (com `ffmpeg` e `ffprobe`) e adicione a pasta `bin` ao PATH.
3. Para compilar o núcleo C, instale o **Microsoft C++ Build Tools** com as ferramentas de desenvolvimento C++.
4. Abra o PowerShell na pasta do projeto e execute:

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
2. Escolha **imagem**, **GIF**, **vídeo** ou detecção automática.
3. Informe o caminho do arquivo ou de uma pasta.
4. Selecione preto e branco, colorido ou Matrix.
5. Escolha o conjunto de caracteres e a largura da arte.
6. Para vídeos, escolha o FPS (padrão 30; máximo 60).
7. Escolha a pasta de saída ou pressione ENTER para usar `exports/`.
8. Depois da conversão, escolha se deseja abrir a prévia no terminal.

Os arquivos exportados são gravados em `exports/` por padrão.

## Caveira personalizada

Para usar uma animação própria no menu, coloque o arquivo GIF em:

```text
assets/skull.gif
```

O programa amostra até 80 quadros do GIF, converte-os para ASCII e repete a animação enquanto o menu estiver aberto. Sem esse arquivo, usa a caveira procedural incluída no código.

## Desempenho

O PIXEL2ASCII combina pré-processamento em C++ (quando o OpenCV está instalado) com o núcleo C gerado pelo Cython. O modo de compatibilidade usa NumPy/Python.

Em microbenchmarks realizados durante o desenvolvimento, a conversão de uma imagem de 1920×1080 para 120 colunas levou aproximadamente **9,65 ms por quadro** com OpenCV Lanczos4 + Cython/C, contra **24,21 ms** com Pillow Lanczos + NumPy naquele computador. Isso representa cerca de **2,5× nessa medição específica**; não é uma promessa de FPS no celular. O resultado real depende do aparelho, resolução, terminal e mídia utilizada.

Para celulares, comece com uma largura entre 60 e 80 caracteres. A prévia animada é limitada a 30 FPS e até 900 quadros para equilibrar fluidez e consumo de memória.

## Testes

Execute os testes automatizados com:

```bash
python -m unittest discover -s tests -v
```

Os testes cobrem conversão de imagem, modos de cor, compatibilidade do núcleo nativo, exportação de GIF, prévia em loop e animação da caveira.

## Estrutura do projeto

```text
PIXEL2ASCII/
├── .github/workflows/tests.yml
├── assets/
│   └── previews/                 # Demonstrações do projeto
├── pixel2ascii/
│   ├── _fastcore.pyx             # Código-fonte Cython
│   ├── _fastcore.c               # C gerado para compilação
│   ├── app.py                    # Interface e menu
│   ├── converter.py              # Conversão de pixels em ASCII
│   ├── media.py                  # Imagens, GIFs, vídeos e prévias
│   └── terminal.py               # Interface e animações do terminal
├── tests/
├── exports/
├── main.py
├── setup.py
├── pyproject.toml
└── requirements.txt
```

## Licença e uso

Uso pessoal e educacional. O projeto utiliza bibliotecas e ferramentas externas; cada uma mantém seus próprios termos e licenças.

---

<div align="center">

**PIXEL2ASCII v1.2.0**  
Desenvolvido por **Henrique Oliveira dos Santos**.

</div>

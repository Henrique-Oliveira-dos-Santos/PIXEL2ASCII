# Changelog

## 1.2.0

- Prévia de GIF e vídeo em loop infinito até ENTER ou Q.
- Quadros ASCII pré-renderizados em memória para evitar recalcular o mesmo conteúdo a cada ciclo.
- Menu com animação de caveira contínua; suporta `assets/skull.gif` como mascote personalizado.
- Adicionado núcleo C nativo gerado por Cython, com fallback automático NumPy/Python.
- Adicionado suporte opcional ao OpenCV/C++ para redimensionar imagens com Lanczos4 mais rapidamente.
- Modo colorido no terminal usa paleta ANSI-256 e evita repetir comandos de cor por caractere.
- FPS de vídeo padrão passa para 30, com seleção de até 60 FPS.
- Qualidade melhorada: Lanczos, JPEG intermediário de qualidade 2 e MP4 H.264 CRF 18.
- Adicionados `setup.py`, `pyproject.toml` e instruções de compilação para Termux, Linux e Windows.
- README reorganizado com demonstrações animadas recortadas das gravações reais no Android.
- Instruções do Termux corrigidas para compilar e executar na pasta privada do aplicativo, evitando bloqueios do Android ao carregar extensões `.so` do armazenamento compartilhado.
- Adicionado fluxo de CI para executar os testes automatizados em várias versões do Python.

## 1.1.0

- Prévia animada de GIF e vídeo no terminal.
- Menu com caveira ASCII sombreada.
- Conversão de pixels vetorizada com NumPy.
- Exportação de vídeo MP4 com áudio original quando disponível.

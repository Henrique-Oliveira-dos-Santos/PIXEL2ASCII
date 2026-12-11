# Changelog

## 1.2.0

- Prévia de GIF e vídeo em loop até ENTER ou Q.
- Quadros ASCII pré-renderizados para reduzir processamento repetido durante a prévia.
- Menu com caveira animada e suporte a GIF personalizado em `assets/skull.gif`.
- Núcleo C nativo gerado por Cython, com fallback NumPy/Python.
- Suporte opcional ao OpenCV/C++ para redimensionamento Lanczos4.
- Renderização colorida ANSI-256 otimizada.
- FPS padrão de vídeo em 30, com seleção de até 60 FPS.
- Melhorias de qualidade na exportação de imagens e vídeos.
- Instruções de compilação para Termux, Linux e Windows.
- Instruções do Termux ajustadas para executar extensões `.so` na área privada do aplicativo.
- Testes automatizados e fluxo de CI.

## 1.1.0

- Prévia animada de GIF e vídeo no terminal.
- Menu com caveira ASCII sombreada.
- Conversão de pixels vetorizada com NumPy.
- Exportação MP4 com áudio original quando disponível.

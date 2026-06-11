# Sistema de Segurança Inteligente com IA (YOLO11 + Tkinter)

![Capa do Projeto](capa.jpg)

Este projeto é um Sistema de Segurança e Monitoramento em tempo real que utiliza Visão Computacional para detectar pessoas e salvar alertas fotográficos automaticamente. Ele conta com uma interface gráfica moderna e de alto contraste (estilo futurista/cyberpunk).

## 🚀 Funcionalidades

- **Detecção de Objetos em Tempo Real:** Utiliza o modelo YOLO11 (Ultralytics) para escanear o feed da câmera.
- **Contador Dinâmico HUD:** Exibe diretamente no vídeo a quantidade de pessoas detectadas.
- **Gatilho de Fotos Automático (Anti-Duplicação):** Salva um print com carimbo de data/hora apenas no instante exato em que uma nova pessoa entra no recinto, otimizando o espaço em disco.
- **Interface Gráfica (GUI):** Desenvolvido em Tkinter com suporte a multi-threading para evitar o travamento da aplicação enquanto a IA processa os frames.

## 🛠️ Tecnologias e Ferramentas

- **Python** (Lógica principal e Programação Orientada a Objetos)
- **Ultralytics YOLO11** (Rede Neural e Inteligência Artificial)
- **OpenCV** (Manipulação de vídeo e renderização de textos/imagens)
- **Tkinter** (Interface Visual Moderna)
- **Threading** (Processamento paralelo multitarefa)

## 📦 Como Executar

1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

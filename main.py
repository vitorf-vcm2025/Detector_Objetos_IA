from __future__ import annotations

import argparse
import threading  # Permite rodar a IA em segundo plano sem travar a janela
import tkinter as tk
from datetime import datetime
from pathlib import Path
import cv2

from ultralytics import YOLO

DEFAULT_MODEL = "yolo11n.pt"


class AppSeguranca:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("YOLO11 - Painel de Controle")
        self.root.geometry("450x350")

        # --- DESIGN FUTURISTA (Cores e Fontes) ---
        self.COR_FUNDO = "#0B0F19"       # Azul escuro quase preto
        self.COR_CARD = "#1E293B"        # Grafite fosco
        self.COR_NEON = "#00FF66"        # Verde Neon
        self.COR_TEXTO = "#F8FAFC"       # Branco suave

        self.root.configure(bg=self.COR_FUNDO)
        self.rodando = False
        self.cap = None                  # Guarda o controle da webcam

        # --- INTERFACE VISUAL ---
        # Título Principal
        lbl_titulo = tk.Label(
            root, text="SISTEMA DE SEGURANÇA IA",
            font=("Orbitron", 16, "bold") if self.detectar_fonte(
                "Orbitron") else ("Arial", 16, "bold"),
            bg=self.COR_FUNDO, fg=self.COR_NEON
        )
        lbl_titulo.pack(pady=25)

        # Card de Status
        self.frame_status = tk.Frame(
            root, bg=self.COR_CARD, bd=2, relief="groove")
        self.frame_status.pack(pady=10, padx=20, fill="x")

        self.lbl_status = tk.Label(
            self.frame_status, text="STATUS: SISTEMA DESATIVADO",
            font=("Arial", 11, "bold"), bg=self.COR_CARD, fg="#EF4444"
        )
        self.lbl_status.pack(pady=15)

        # Botão Iniciar (Estilo Neon)
        self.btn_controlar = tk.Button(
            root, text="LIGAR SCANNER", font=("Arial", 12, "bold"),
            bg=self.COR_FUNDO, fg=self.COR_NEON,
            activebackground=self.COR_NEON, activeforeground=self.COR_FUNDO,
            bd=2, relief="flat", highlightthickness=2,
            highlightbackground=self.COR_NEON,
            command=self.alternar_sistema, width=20, height=2
        )
        self.btn_controlar.pack(pady=30)

        self.btn_controlar.config(highlightcolor=self.COR_NEON, borderwidth=1)

    def detectar_fonte(self, nome_fonte: str) -> bool:
        """Verifica se a fonte futurista está instalada no Windows."""
        from tkinter import font
        return nome_fonte in font.families()

    def alternar_sistema(self) -> None:
        if not self.rodando:
            self.rodando = True
            self.lbl_status.config(
                text="STATUS: SCANNER ATIVO", fg=self.COR_NEON)
            self.btn_controlar.config(text="DESLIGAR SCANNER", fg="#EF4444")

            # Executa o YOLO em uma Thread separada
            self.thread_ia = threading.Thread(
                target=self.executar_yolo, daemon=True)
            self.thread_ia.start()
        else:
            self.rodando = False
            # O próprio loop da thread vai notar que self.rodando virou False e vai fechar tudo de forma limpa

    def executar_yolo(self) -> None:
        pasta_prints = Path("prints")
        pasta_prints.mkdir(exist_ok=True)

        # Carrega o modelo
        model = YOLO(DEFAULT_MODEL)

        # Abrimos a webcam forçando o DirectShow (CAP_DSHOW) para evitar o erro de travamento do Windows
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        # Configura uma resolução padrão estável
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        pessoa_detectada_no_frame_anterior = False

        while self.rodando:
            ret, frame = self.cap.read()
            if not ret:
                print(
                    "[ERRO] Não foi possível acessar a webcam. Verifique se ela não está aberta em outro app.")
                break

            # Passamos o frame capturado direto para o YOLO rodar a previsão
            results = model.predict(source=frame, conf=0.35, verbose=False)

            if len(results) == 0:
                continue

            r = results[0]
            frame_desenhado = r.plot()

            # Contagem de pessoas
            quant_pessoas = sum(
                1 for box in r.boxes if r.names[int(box.cls[0])] == "person")

            agora = datetime.now()
            data_hora_texto = agora.strftime("%d/%m/%Y %H:%M:%S")
            data_hora_arquivo = agora.strftime("%Y%m%d_%H%M%S_%f")

            # Gatilho do Print Automático
            if quant_pessoas > 0:
                if not pessoa_detectada_no_frame_anterior:
                    print(
                        f"[ALERTA] Instante: {data_hora_texto} - Pessoa detectada! Salvando print...")
                    frame_print = frame_desenhado.copy()
                    cv2.rectangle(frame_print, (10, 430),
                                  (280, 470), (0, 0, 0), -1)
                    cv2.putText(
                        frame_print, data_hora_texto, (20, 455),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,
                                                        255, 255), 1, cv2.LINE_AA
                    )
                    cv2.imwrite(
                        str(pasta_prints / f"detectado_{data_hora_arquivo}.jpg"), frame_print)
                    pessoa_detectada_no_frame_anterior = True
            else:
                pessoa_detectada_no_frame_anterior = False

            # Painel HUD Superior no Vídeo
            cv2.rectangle(frame_desenhado, (10, 15), (220, 55), (0, 0, 0), -1)
            cv2.putText(
                frame_desenhado, f"Pessoas: {quant_pessoas}", (20, 42),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2, cv2.LINE_AA
            )

            # Mostra o feed de vídeo na janela do OpenCV
            cv2.imshow("YOLO11 - Feed de Video", frame_desenhado)

            # Mantém a janela responsiva e checa se o 'q' foi apertado na janela de vídeo
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        # Finalização limpa ao desligar o scanner ou fechar
        if self.cap is not None:
            self.cap.release()
        cv2.destroyAllWindows()

        # Reseta os botões da interface de volta para o estado inicial
        self.rodando = False
        self.lbl_status.config(text="STATUS: SISTEMA DESATIVADO", fg="#EF4444")
        self.btn_controlar.config(text="LIGAR SCANNER", fg=self.COR_NEON)


if __name__ == "__main__":
    root = tk.Tk()
    app = AppSeguranca(root)
    root.mainloop()

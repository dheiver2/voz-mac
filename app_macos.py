"""
Interface nativa macOS — menu bar app com painel flutuante.
Fica na barra de menus, abre painel ao clicar, grava com botão ou atalho ⌘R.
"""

import os
import threading
import rumps
import AppKit
import objc
from Foundation import NSObject, NSTimer
import voice
from listener import carregar_modelo, _transcrever
from commander import processar
import sounddevice as sd
import numpy as np

SAMPLE_RATE = 16_000
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
ICON_IDLE    = "🎙️"
ICON_REC     = "🔴"
ICON_THINK   = "💭"

# ── Painel flutuante ──────────────────────────────────────────────────────────

class PainelVoz(AppKit.NSPanel):
    """Painel semitransparente flutuante que mostra status + histórico."""

    @classmethod
    def criar(cls):
        w, h = 360, 220
        screen = AppKit.NSScreen.mainScreen().frame()
        x = screen.size.width - w - 20
        y = screen.size.height - h - 60

        panel = cls.alloc().initWithContentRect_styleMask_backing_defer_(
            AppKit.NSMakeRect(x, y, w, h),
            AppKit.NSWindowStyleMaskBorderless
            | AppKit.NSWindowStyleMaskNonactivatingPanel,
            AppKit.NSBackingStoreBuffered,
            False,
        )
        panel.setLevel_(AppKit.NSFloatingWindowLevel)
        panel.setOpaque_(False)
        panel.setAlphaValue_(0.95)
        panel.setMovableByWindowBackground_(True)
        panel.setCollectionBehavior_(
            AppKit.NSWindowCollectionBehaviorCanJoinAllSpaces
            | AppKit.NSWindowCollectionBehaviorStationary
        )

        # fundo arredondado
        view = AppKit.NSView.alloc().initWithFrame_(AppKit.NSMakeRect(0, 0, w, h))
        view.setWantsLayer_(True)
        view.layer().setBackgroundColor_(
            AppKit.NSColor.colorWithRed_green_blue_alpha_(0.08, 0.06, 0.18, 0.92).CGColor()
        )
        view.layer().setCornerRadius_(16)
        panel.setContentView_(view)

        # título
        titulo = AppKit.NSTextField.labelWithString_("Voz Mac")
        titulo.setFrame_(AppKit.NSMakeRect(16, h - 38, w - 32, 24))
        titulo.setFont_(AppKit.NSFont.boldSystemFontOfSize_(15))
        titulo.setTextColor_(AppKit.NSColor.colorWithRed_green_blue_alpha_(0.7, 0.6, 1.0, 1.0))
        titulo.setEditable_(False)
        titulo.setBackgroundColor_(AppKit.NSColor.clearColor())
        view.addSubview_(titulo)

        # indicador de status
        panel._status_field = AppKit.NSTextField.labelWithString_("Aguardando…")
        panel._status_field.setFrame_(AppKit.NSMakeRect(16, h - 64, w - 32, 20))
        panel._status_field.setFont_(AppKit.NSFont.systemFontOfSize_(12))
        panel._status_field.setTextColor_(AppKit.NSColor.colorWithWhite_alpha_(0.6, 1.0))
        panel._status_field.setEditable_(False)
        panel._status_field.setBackgroundColor_(AppKit.NSColor.clearColor())
        view.addSubview_(panel._status_field)

        # balão: você disse
        panel._voce_field = cls._criar_label(view, "", 16, h - 110, w - 32, 40, 13,
                                              AppKit.NSColor.whiteColor())
        # balão: resposta
        panel._resp_field = cls._criar_label(view, "", 16, h - 168, w - 32, 50, 13,
                                              AppKit.NSColor.colorWithRed_green_blue_alpha_(0.7, 0.6, 1.0, 1.0))

        # botão gravar
        btn = AppKit.NSButton.alloc().initWithFrame_(
            AppKit.NSMakeRect(w // 2 - 48, 12, 96, 32)
        )
        btn.setTitle_("⌘R  Gravar")
        btn.setBezelStyle_(AppKit.NSBezelStyleRounded)
        btn.setKeyEquivalent_("r")
        btn.setKeyEquivalentModifierMask_(AppKit.NSEventModifierFlagCommand)
        btn.setTarget_(panel)
        btn.setAction_(objc.selector(panel.botaoGravar_, selector=b"botaoGravar:",
                                     signature=b"v@:@"))
        view.addSubview_(btn)
        panel._btn = btn
        panel._gravando = False

        return panel

    @staticmethod
    def _criar_label(parent, texto, x, y, w, h, size, cor):
        f = AppKit.NSTextField.labelWithString_(texto)
        f.setFrame_(AppKit.NSMakeRect(x, y, w, h))
        f.setFont_(AppKit.NSFont.systemFontOfSize_(size))
        f.setTextColor_(cor)
        f.setEditable_(False)
        f.setBackgroundColor_(AppKit.NSColor.clearColor())
        f.setLineBreakMode_(AppKit.NSLineBreakByWordWrapping)
        f.setMaximumNumberOfLines_(3)
        parent.addSubview_(f)
        return f

    def definir_status(self, texto):
        def _upd():
            self._status_field.setStringValue_(texto)
        AppKit.NSOperationQueue.mainQueue().addOperationWithBlock_(_upd)

    def definir_voce(self, texto):
        def _upd():
            self._voce_field.setStringValue_(f"Você: {texto}" if texto else "")
        AppKit.NSOperationQueue.mainQueue().addOperationWithBlock_(_upd)

    def definir_resposta(self, texto):
        def _upd():
            self._resp_field.setStringValue_(f"IA: {texto}" if texto else "")
        AppKit.NSOperationQueue.mainQueue().addOperationWithBlock_(_upd)

    def botaoGravar_(self, sender):
        if not self._gravando:
            VozMacApp.instancia.iniciar_gravacao()
        else:
            VozMacApp.instancia.parar_gravacao()


# ── App menu bar ──────────────────────────────────────────────────────────────

class VozMacApp(rumps.App):
    instancia = None

    def __init__(self):
        super().__init__("🎙️", quit_button=None)
        VozMacApp.instancia = self
        self.menu = [
            rumps.MenuItem("Mostrar painel", callback=self.toggle_painel),
            rumps.MenuItem("⌘R  Gravar", callback=self.toggle_gravacao),
            None,
            rumps.MenuItem("Sair", callback=self.sair),
        ]
        self._painel: PainelVoz | None = None
        self._gravando = False
        self._frames: list = []
        self._stream = None
        self._painel_visivel = False

        # carrega modelo Whisper em background
        threading.Thread(target=self._inicializar, daemon=True).start()

        # abre o painel automaticamente ao iniciar
        threading.Timer(0.5, self._abrir_painel_inicial).start()

    def _abrir_painel_inicial(self):
        def _upd():
            self.toggle_painel()
        AppKit.NSOperationQueue.mainQueue().addOperationWithBlock_(_upd)

    def _inicializar(self):
        self._atualizar_status("Carregando Whisper…")
        carregar_modelo(WHISPER_MODEL)
        self._atualizar_status("Aguardando…")
        voice.falar("Pronta.", bloquear=False)

    # ── painel ────────────────────────────────────────────────────────────────

    @rumps.clicked("Mostrar painel")
    def toggle_painel(self, _=None):
        if self._painel is None:
            self._painel = PainelVoz.criar()
        if self._painel_visivel:
            self._painel.orderOut_(None)
            self._painel_visivel = False
        else:
            self._painel.makeKeyAndOrderFront_(None)
            self._painel_visivel = True

    # ── gravação ──────────────────────────────────────────────────────────────

    @rumps.clicked("⌘R  Gravar")
    def toggle_gravacao(self, _=None):
        if not self._gravando:
            self.iniciar_gravacao()
        else:
            self.parar_gravacao()

    def iniciar_gravacao(self):
        self._gravando = True
        self._frames = []
        self.title = ICON_REC
        self._atualizar_status("Gravando… (clique em Gravar para parar)")
        voice.parar()

        def _cb(indata, frames, time, status):
            if self._gravando:
                self._frames.append(indata[:, 0].copy())

        self._stream = sd.InputStream(
            samplerate=SAMPLE_RATE, channels=1, dtype="float32",
            blocksize=1024, callback=_cb
        )
        self._stream.start()

    def parar_gravacao(self):
        self._gravando = False
        self.title = ICON_THINK
        self._atualizar_status("Processando…")
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None
        frames = self._frames.copy()
        threading.Thread(target=self._processar, args=(frames,), daemon=True).start()

    def _processar(self, frames):
        if not frames:
            self._atualizar_status("Nenhum áudio captado.")
            self.title = ICON_IDLE
            return
        audio = np.concatenate(frames)
        texto = _transcrever(audio)
        if not texto:
            self._atualizar_status("Não entendi. Tente novamente.")
            self.title = ICON_IDLE
            return

        if self._painel:
            self._painel.definir_voce(texto)
        self._atualizar_status("IA interpretando…")

        processar(texto, on_resposta=self._painel.definir_resposta if self._painel else None)

        self.title = ICON_IDLE
        self._atualizar_status("Aguardando…")

    # ── helpers ───────────────────────────────────────────────────────────────

    def _atualizar_status(self, msg):
        if self._painel:
            self._painel.definir_status(msg)

    @rumps.clicked("Sair")
    def sair(self, _):
        voice.parar()
        rumps.quit_application()


# ── entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    VozMacApp().run()

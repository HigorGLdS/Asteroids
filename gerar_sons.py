from pydub.generators import Sine


def gerar_som_tiro():
    som = Sine(800).to_audio_segment(duration=120).apply_gain(-3)
    som.export("sons/tiro.wav", format="wav")


def gerar_som_explosao():
    som = Sine(60).to_audio_segment(duration=500).fade_out(200).apply_gain(-2)
    som.export("sons/explosao.wav", format="wav")


def gerar_trilha():
    trilha = Sine(200).to_audio_segment(duration=1000).fade_in(200).fade_out(200)
    trilha = trilha * 30  # repete para deixar mais longa
    trilha.export("sons/trilha.mp3", format="wav")


gerar_som_tiro()
gerar_som_explosao()
gerar_trilha()
print("✅ Sons gerados em /sons/")

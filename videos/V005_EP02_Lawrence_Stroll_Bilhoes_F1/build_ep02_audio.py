#!/usr/bin/env python3
"""EP02 Audio Pipeline — 4 continuous Algenib PT-BR blocks, phonetic dictionary, zero mid-speech silenceremove, -14 LUFS + faster-whisper."""
import base64
import json
import subprocess
import urllib.request
from pathlib import Path
import numpy as np

ROOT = Path("/home/antigravity/f1-channel-factory")
BASE = ROOT / "videos/V005_EP02_Lawrence_Stroll_Bilhoes_F1"
AUD = BASE / "02_roteiro_e_audio"
AUD.mkdir(parents=True, exist_ok=True)
BGM = ROOT / "videos/V004_EP01_Brawn_GP_2009_1_Libra/02_roteiro_e_audio/ep01_bgm_bed.wav"

VOICE = "Algenib"
MODEL = "gemini-2.5-flash-preview-tts"
DIRECTOR = (
    "Narre em português do Brasil com tom grave, envolvente e ritmo natural de documentário investigativo de Fórmula 1, "
    "mantendo o mesmo timbre e velocidade constantes do início ao fim, com dicção 100% brasileira e sem sotaque inglês: "
)

BLOCKS = [
    (
        "c1_hook_luxo",
        "Você gastaria 80 milhões de dólares para colocar seu filho na Fórmula Um, sabendo que essa aposta poderia virar um império de 3,2 bilhões? "
        "Na internet, todo mundo faz a mesma piada: que Lórens Stról queimou uma fortuna sem fundo só para bancar o hobby de Lânce Stról no grid. "
        "Ele comprou equipes na base, pagou cerca de 80 milhões de dólares para colocar o filho na Uíliams, comprou uma escuderia inteira da Fórmula Um, assumiu a montadora Éston Mártin, construiu uma fábrica de mais de 200 milhões de libras em Sílverstone e ainda contratou Êidrian Níui por até 30 milhões de libras por ano. "
        "Parece loucura. Só que quando você abre os balanços oficiais no Reino Unido, descobre a virada que quase ninguém na Fórmula Um te contou: Lórens Stról não perdeu dinheiro. Ele transformou o capricho do filho em um dos negócios mais lucrativos da história do esporte. "
        "Antes de pisar no padóque da Fórmula Um, o canadense Lórens Stról já era um mestre em multiplicar marcas de luxo. Ele fez fortuna levando a Tómi Rilfíguer e a Máicol Córs para o topo do mercado global de moda, transformando a Máicol Córs em uma abertura de capital bilionária."
    ),
    (
        "c2_iate_base",
        "E o estilo de vida dele sempre acompanhou essa conta bancária. Stról foi dono do circuito privado de Mont-Tremblant, no Canadá, montou uma das coleções de Ferraris clássicas mais caras do planeta, incluindo uma lendária 250 Gê Tê Ó, e circula pelos mares em um superiate construído sob medida pela holandesa Fidship, batizado de Fêith. "
        "O modelo mais recente, entregue em 2025, tem 80 metros de comprimento, vale cerca de 200 milhões de dólares e custa até 20 milhões de dólares por ano só para manter navegando. "
        "Curiosidade de bastidor: o Fêith anterior dele, de quase 97 metros, foi vendido para outro pai bilionário do grid, Máicol Latífi, pai de Nícolas Latífi. "
        "Quando um homem desse tamanho decide que o filho vai correr na Fórmula Um, ele não pede patrocínio. Ele compra a estrutura inteira. "
        "Para garantir que Lânce Stról chegasse preparado à Fórmula Um, Lórens não economizou um centavo nas categorias de base. Ele investiu diretamente na Prêma, a equipe mais dominante da Fórmula Três europeia, contratou engenheiros exclusivos e bancou programas privados de testes com carros antigos de Fórmula Um ao redor do mundo. "
        "O plano funcionou no papel: Lânce venceu a Fórmula Três Europeia em 2016 e estreou na Fórmula Um pela Uíliams em 2017, com apenas 18 anos. "
        "Segundo estimativas da imprensa europeia, o pacote completo até a chegada e manutenção na Uíliams, somando base, testes privados, simulador dedicado e aportes financeiros na equipe inglesa, girou em torno de 80 milhões de dólares. "
        "Mas em 2018, a Uíliams afundou no fundo do pelotão. Lânce estava preso no pior carro do grid. E foi exatamente aí que Lórens Stról decidiu parar de alugar assentos, e comprou a própria equipe."
    ),
    (
        "c3_forceindia_newey",
        "Em agosto de 2018, a equipe Fórce Índia entrou em administração judicial em Londres, afundada em dívidas com fornecedores e até com o próprio piloto Sérgio Pêres. "
        "Lórens Stról reuniu um consórcio de investidores bilionários e arrematou a equipe inteira por apenas 90 milhões de libras, assumindo outros 15 milhões em dívidas. Na época, muita gente chamou de exagero. "
        "Só que o momento escolhido por Stról foi cirúrgico: ele fechou a compra exatamente seis meses antes de a primeira temporada de Dráive tu Surváive estrear na Netflix, o fenômeno que explodiu a audiência global e multiplicou o valor de todas as equipes da Fórmula Um. "
        "Em 2020, Stról dobrou a aposta. Liderando outro consórcio, injetou 182 milhões de libras na icônica montadora britânica Éston Mártin, assumiu o comando executivo e rebatizou sua equipe de Fórmula Um com o verde britânico mais famoso do mundo. "
        "A partir daí, a torneira abriu em escala industrial. Stról construiu em Sílverstone um campus tecnológico totalmente novo, com túnel de vento próprio de última geração, em um projeto avaliado em mais de 200 milhões de libras. "
        "Os balanços oficiais da equipe no Reino Unido mostram o salto: o quadro de funcionários chegou a 996 pessoas, e a receita anual disparou para 344 milhões de libras. "
        "Para pilotar ao lado do filho, cuja empresa pessoal recebeu cerca de 12,2 milhões de dólares da equipe em 2025, Stról trouxe primeiro o tetracampeão Sebastian Fétel e depois o bicampeão Fernando Alonso. "
        "Mas a maior cartada veio nos bastidores da engenharia: em 2024, Stról convenceu Êidrian Níui, o maior projetista da história da Fórmula Um, a deixar a Red Bull e assinar com a Éston Mártin por um pacote reportado entre 20 e 30 milhões de libras por ano, além de participação societária na equipe."
    ),
    (
        "c4_payoff_cta",
        "Na pista, Lânce Stról continua sendo o alvo favorito das críticas, frequentemente superado com folga por Fernando Alonso. Mas fora da pista, a matemática conta uma história completamente diferente. "
        "Lembra dos 90 milhões de libras que o consórcio de Stról pagou pela Fórce Índia falida em 2018? Em 2023, o fundo americano Árctos Pártners comprou uma fatia minoritária avaliando a equipe em um bilhão de libras. "
        "Em 2024, o consórcio de Stról vendeu novas fatias da equipe e levantou 632 milhões de libras em caixa, dinheiro usado inclusive para fortalecer a própria montadora Éston Mártin. "
        "Segundo a Forbes, a Éston Mártin de Fórmula Um passou a valer 3,2 bilhões de dólares, a quinta equipe mais valiosa do grid. "
        "E como Stról quase sempre investe através de consórcios, dividindo o risco com sócios bilionários, o resultado no bolso dele foi brutal: em 2016, antes de entrar na Fórmula Um, a fortuna de Lórens Stról era estimada em 2,4 bilhões de dólares. Depois de entrar na Fórmula Um, saltou para cerca de 3,8 bilhões. "
        "Ele pode ainda não ter dado um título mundial ao filho. Mas transformou a piada do padóque em mais de um bilhão de dólares de valorização. "
        "E você: acha que Lórens Stról vai finalmente ganhar um título com Êidrian Níui e Fernando Alonso, ou manter o filho no carro vai custar esse sonho? "
        "Escreve nos comentários, e se inscreve aqui no Sob a Viseira para o próximo bastidor bilionário da Fórmula Um."
    ),
]


def load_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("GEMINI_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("GEMINI_API_KEY not found")


def main():
    api_key = load_key()
    wavs = []
    for name, text in BLOCKS:
        pcm = AUD / f"{name}.pcm"
        wav = AUD / f"{name}.wav"
        if not wav.exists() or wav.stat().st_size < 50_000:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={api_key}"
            payload = {
                "contents": [{"parts": [{"text": DIRECTOR + text}]}],
                "generationConfig": {
                    "responseModalities": ["AUDIO"],
                    "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
                },
            }
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                res = json.loads(resp.read().decode("utf-8"))
            pcm.write_bytes(base64.b64decode(res["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]))
            # Trim ONLY start/end silence at -50dB (ZERO mid-speech silenceremove!) + -16 LUFS chunk leveling
            subprocess.run([
                "ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(pcm),
                "-af", "silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,apad=pad_dur=0.35,loudnorm=I=-16:TP=-1.5:LRA=6",
                "-ar", "48000", "-ac", "2", str(wav)
            ], check=True, stderr=subprocess.DEVNULL)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(wav)]).decode().strip())
        print(f"[BLOCK OK] {name} | {dur:.2f}s", flush=True)
        wavs.append(wav)

    # Concat 4 smooth blocks
    concat_txt = AUD / "_concat.txt"
    concat_txt.write_text("\n".join(f"file '{w}'" for w in wavs), encoding="utf-8")
    voice_full = AUD / "voice_ep02_smooth.wav"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", str(voice_full)], check=True, stderr=subprocess.DEVNULL)
    vdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice_full)]).decode().strip())

    # Mix with subtle ducked BGM -> -14 LUFS master
    master = AUD / "ep02_master_mix.wav"
    fc = (
        f"[1:a]aloop=loop=-1:size=2e+09,atrim=duration={vdur + 0.8:.2f},asetpts=PTS-STARTPTS,"
        f"volume=0.13,afade=t=in:st=0:d=1.5,afade=t=out:st={vdur - 1.5:.2f}:d=2.2[bg];"
        f"[0:a]apad=pad_dur=0.8[v];"
        f"[v][bg]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.3:LRA=5[out]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", str(voice_full), "-i", str(BGM),
        "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(master)
    ], check=True, stderr=subprocess.DEVNULL)
    mdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(master)]).decode().strip())
    print(f"[MASTER OK] {master.name} | dur={mdur:.2f}s", flush=True)

    # Exact faster-whisper word & segment sync
    from faster_whisper import WhisperModel
    raw_pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(voice_full), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
    audio_np = np.frombuffer(raw_pcm, dtype=np.float32)
    model = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=2)
    segs_iter, _ = model.transcribe(audio_np, language="pt", beam_size=1, word_timestamps=True)
    segs, words = [], []
    for s in segs_iter:
        segs.append({"start": round(float(s.start), 2), "end": round(float(s.end), 2), "text": s.text.strip()})
        for w in (s.words or []):
            words.append({"start": round(float(w.start), 3), "end": round(float(w.end), 3), "word": w.word.strip()})
    (AUD / "whisper_ep02_segments.json").write_text(json.dumps(segs, ensure_ascii=False, indent=2), encoding="utf-8")
    (AUD / "whisper_ep02_words.json").write_text(json.dumps({"segments": segs, "words": words}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[WHISPER OK] {len(segs)} segments | {len(words)} words | end={segs[-1]['end']:.2f}s", flush=True)


if __name__ == "__main__":
    main()

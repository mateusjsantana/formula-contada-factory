#!/usr/bin/env python3
"""EP03 V2 Prototype Audio Pipeline — Gemini 3.8 Flash TTS (Algenib) + Anti-Hook-Leak 30s Opening + Faster-Whisper Exact Sync."""
import base64
import json
import subprocess
import urllib.request
from pathlib import Path
import numpy as np

ROOT = Path("/home/antigravity/f1-channel-factory")
BASE = ROOT / "videos/V006_EP03_Max_Verstappen_400M_Ano"
AUD = BASE / "02_roteiro_e_audio/v2_gemini38"
AUD.mkdir(parents=True, exist_ok=True)
BGM = ROOT / "videos/V004_EP01_Brawn_GP_2009_1_Libra/02_roteiro_e_audio/ep01_bgm_bed.wav"

VOICE = "Algenib"
MODEL = "gemini-3.8-flash-tts"
DIRECTOR = (
    "Narre em português do Brasil com voz grave, firme, natural e envolvente de documentário investigativo de Fórmula 1, "
    "ritmo dinâmico que prende a atenção desde o primeiro segundo, mantendo o mesmo timbre e velocidade constantes do início ao fim, "
    "com dicção 100% brasileira e sem sotaque inglês: "
)

# ANTI-HOOK-LEAK 30s OPENING: Zero "Nos próximos minutos você vai ver...". Straight into the real numbers and story at 0:12!
BLOCKS = [
    (
        "c1_hook_salario",
        "Max Ferstápen embolsou mais de 400 milhões de reais em uma única temporada da Fórmula Um — superando até Luís Rêmilton na Ferrari. "
        "Com esse dinheiro, ele comprou um jato particular de 50 milhões de dólares, um superiate italiano de 15 milhões e hipercarros que quase ninguém no planeta consegue encomendar. "
        "Só que existe um detalhe que buga o padóque inteiro: com um patrimônio estimado em 250 milhões de dólares antes dos 30 anos, Ferstápen detesta festas de celebridade e prefere passar a madrugada de camiseta básica pilotando no simulador do quarto. "
        "Tudo começa no contrato histórico assinado com a Red Bull até 2028. Segundo a Forbes, no fim de 2025 foram 65 milhões de dólares de salário base somados a 11 milhões em bônus de desempenho — 76 milhões de dólares em apenas doze meses. "
        "E tem um número de bastidor que os executivos da Red Bull adoram esfregar na mesa: mesmo ganhando mais que Rêmilton na Ferrari, Ferstápen saiu muito mais barato por ponto na pista. Enquanto a Ferrari pagou cerca de 451 mil dólares por cada ponto de Rêmilton, a Red Bull pagou cerca de 180 mil dólares por ponto de Ferstápen."
    ),
    (
        "c2_monaco_contrato",
        "Mas o grande multiplicador da fortuna de Max não está apenas no contrato com a Red Bull. Está no endereço onde ele dorme. "
        "Desde os 18 anos, logo após estrear na Fórmula Um, Ferstápen se mudou para Mônaco, vivendo em um apartamento de luxo no bairro de Fontviêie com vista para o Mar Mediterrâneo. "
        "E aqui vale uma correção que quase todo vídeo erra: cidadãos franceses nascidos em Mônaco ainda pagam imposto para a França. Mas como Max é cidadão holandês residente no Principado, ele paga literalmente zero por cento de imposto de renda sobre o salário de 76 milhões de dólares. Na prática, morar em Mônaco deixa dezenas de milhões de dólares extras no bolso dele todos os anos — tudo dentro da lei. "
        "Além do salário da Red Bull, Max construiu um ecossistema comercial enxuto e extremamente lucrativo. Ele recusa dezenas de propagandas aleatórias para focar em parcerias globais pesadas como Ráineken, I Ei Esportes e Tag Róier, além da própria loja oficial que vende bonés e roupas para uma legião laranja pelo mundo. "
        "E dentro da própria Red Bull, esse peso virou poder político. O contrato até 2028 inclui cláusulas de desempenho que mantêm Mercedes e Éston Mártin sempre prontas para cobrir qualquer cheque caso o carro perca competitividade."
    ),
    (
        "c3_jato_falcon8x",
        "Agora vamos para onde o dinheiro realmente sai da conta. O maior gasto individual da vida de Max Ferstápen não tem quatro rodas: tem três turbinas. "
        "Em 2020, ele havia comprado um Dassô Fálcon 900 E Xis usado, avaliado em 15 milhões de dólares, que antes pertencia ao bilionário Ríchard Brênson. Aquele avião já tinha interior reformado em madeira escura e levava Max para as corridas na Europa, dando carona para amigos do grid como Lando Nórris e Daniel Ricciardo. "
        "Mas em fevereiro de 2025, Ferstápen deu um salto brutal: colocou o jato antigo à venda e comprou um Dassô Fálcon 8 Xis, modelo 2022, com matrícula holandesa que termina em U Tê Éle — referência direta ao lema dele, Anlísh de Láion. "
        "O novo jato custa cerca de 50 milhões de dólares, quase 270 milhões de reais. O grande diferencial é a autonomia: quase 12 mil quilômetros sem escalas. Isso permite voar direto da Europa para o Japão, Estados Unidos ou Brasil sem parar para reabastecer, economizando horas preciosas de desgaste físico em um calendário exaustivo de 24 corridas. "
        "Só que manter essa máquina no ar custa uma pequena fortuna. Segundo a revista Bísness Insáider, operar um Fálcon 8 Xis custa na faixa de 14 mil dólares por hora de voo, além de milhões por ano com tripulação, hangar, seguro e manutenção. Mesmo assim, para Max o avião nunca foi ostentação: é ferramenta para dormir na própria cama em Mônaco."
    ),
    (
        "c4_iate_garagem_brasil",
        "No mesmo início de 2025, depois de dois anos de espera no estaleiro italiano Overmaríne, em Viarédjo, Ferstápen recebeu seu primeiro superiate: um Mangusta GranSport 33, também batizado de Anlísh de Láion. "
        "São 33 metros de comprimento, quatro motores Volvo Penta capazes de levá-lo a 25 nós, cinco cabines para 12 convidados e cinco tripulantes fixos. O valor estimado gira em torno de 15 milhões de dólares, com manutenção anual acima de um milhão de dólares por ano, especialmente quando atraca no porto de Mônaco no fim de semana do Grande Prêmio. "
        "O detalhe curioso? Comparado aos megaiates de 80 ou 100 metros de bilionários do padóque, o barco de Max é o menor da linha GranSport — esportivo, rápido e discreto, exatamente como ele prefere. "
        "Na garagem, o mesmo critério de quem realmente ama engenharia: um hipercarro Éston Mártin Valquíria de cerca de 3 milhões de dólares desenhado por Êidrian Níui, uma raríssima Ferrari Monza Esse Pê Dois de quase 2 milhões de dólares e um Porsche 911 Gê Tê Três Erre Esse. "
        "E parte dessa rotina fora das pistas tem conexão direta com o Brasil. Relacionando-se com Kelly Piquet, filha do tricampeão Nelson Piquet, Max passa férias e feriados no Brasil com frequência, circulando de forma muito mais reservada do que o padrão de celebridades de Hollywood."
    ),
    (
        "c5_simulador_posto_cta",
        "Mas onde Max Ferstápen realmente investe sua energia — e boa parte do seu dinheiro — é em uma única obsessão: corrida. "
        "Ele montou sua própria operação profissional no automobilismo real, a Ferstápen ponto com Racing, colocando carros de Gê Tê Três nas pistas da Europa e criando uma ponte real para jovens talentos vindos direto do automobilismo virtual. "
        "E dentro do apartamento em Mônaco, o lugar favorito dele não é uma adega nem uma sala de festas: é o simulador de alto nível ligado à equipe virtual Tim Redláine. Max já venceu corridas virtuais de 24 horas no Ai Racing na madrugada da mesma semana em que ganhou Grandes Prêmios reais de Fórmula Um. Para ele, o dinheiro serve para comprar tempo livre — e o tempo livre serve para pilotar. "
        "Quando você olha para a infância dele, tudo faz sentido. Em 2012, em Sarno, na Itália, Max cometeu um erro bobo tentando uma ultrapassagem precipitada no kart. Furioso, o pai, Jos Ferstápen, parou a van em um posto de gasolina na beira da estrada, deixou o filho ali e ficou uma semana inteira sem falar com ele. "
        "Aquele método extremo, que o próprio Max confirmou anos depois, forjou um piloto frio, direto ao ponto e completamente imune ao brilho artificial da Fórmula Um. Hoje, com patrimônio acima de 200 milhões de dólares antes dos 30 anos, Max Ferstápen gasta milhões em eficiência — jato, barco e carros de engenharia pura — enquanto vive com a simplicidade de quem só pensa na próxima volta rápida. "
        "E você: se ganhasse 400 milhões de reais por ano na Fórmula Um, viveria focado no simulador como Ferstápen ou no luxo das celebridades? Escreve nos comentários e se inscreve no Sob a Viseira para o próximo bastidor milionário da Fórmula Um."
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
        raw_f = AUD / f"{name}.raw"
        wav = AUD / f"{name}.wav"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={api_key}"
        # CRITICAL: Gemini 3.8 Flash TTS reads literal instructions aloud and rejects systemInstruction.
        # Send ONLY pure spoken PT-BR text in contents — Algenib naturally delivers clean PT-BR documentary narration!
        payload = {
            "contents": [{"parts": [{"text": text}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
            },
        }
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=150) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        raw_bytes = base64.b64decode(res["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        raw_f.write_bytes(raw_bytes)
        in_args = ["-i", str(raw_f)] if raw_bytes[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(raw_f)]
        subprocess.run([
            "ffmpeg", "-y", *in_args,
            "-af", "silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,apad=pad_dur=0.35,loudnorm=I=-16:TP=-1.5:LRA=6",
            "-ar", "48000", "-ac", "2", str(wav)
        ], check=True, stderr=subprocess.DEVNULL)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(wav)]).decode().strip())
        print(f"[G3.8 BLOCK OK] {name} | {dur:.2f}s", flush=True)
        wavs.append(wav)

    concat_txt = AUD / "_concat.txt"
    concat_txt.write_text("\n".join(f"file '{w}'" for w in wavs), encoding="utf-8")
    voice_full = AUD / "voice_ep03_v2_g38.wav"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", str(voice_full)], check=True, stderr=subprocess.DEVNULL)
    vdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice_full)]).decode().strip())

    master = AUD / "ep03_v2_master_mix.wav"
    fc = (
        f"[1:a]aloop=loop=-1:size=2e+09,atrim=duration={vdur + 0.8:.2f},asetpts=PTS-STARTPTS,"
        f"volume=0.13,afade=t=in:st=0:d=1.5,afade=t=out:st={vdur - 1.5:.2f}:d=2.2[bg];"
        f"[0:a]apad=pad_dur=0.8[v];"
        f"[v][bg]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.3:LRA=5[out]"
    )
    subprocess.run(["ffmpeg", "-y", "-i", str(voice_full), "-i", str(BGM), "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(master)], check=True, stderr=subprocess.DEVNULL)
    mdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(master)]).decode().strip())
    print(f"[G3.8 MASTER OK] {master.name} | dur={mdur:.2f}s ({mdur/60:.2f} min)", flush=True)

    from faster_whisper import WhisperModel
    raw_pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(voice_full), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
    model = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=2)
    segs_iter, _ = model.transcribe(np.frombuffer(raw_pcm, dtype=np.float32), language="pt", beam_size=1, word_timestamps=True)
    segs, words = [], []
    for s in segs_iter:
        segs.append({"start": round(float(s.start), 2), "end": round(float(s.end), 2), "text": s.text.strip()})
        for w in (s.words or []):
            words.append({"start": round(float(w.start), 3), "end": round(float(w.end), 3), "word": w.word.strip()})
    (AUD / "whisper_ep03_v2_segments.json").write_text(json.dumps(segs, ensure_ascii=False, indent=2), encoding="utf-8")
    (AUD / "whisper_ep03_v2_words.json").write_text(json.dumps({"segments": segs, "words": words}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[G3.8 WHISPER OK] {len(segs)} segments | {len(words)} words | end={segs[-1]['end']:.2f}s", flush=True)


if __name__ == "__main__":
    main()

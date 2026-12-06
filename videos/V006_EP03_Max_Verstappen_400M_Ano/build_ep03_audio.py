#!/usr/bin/env python3
"""EP03 Audio Pipeline — 5 continuous Algenib PT-BR blocks (~8m30s, 8m+ mid-roll sweet spot!), phonetic dictionary, zero mid-speech silenceremove, -14 LUFS + faster-whisper."""
import base64
import json
import subprocess
import urllib.request
from pathlib import Path
import numpy as np

ROOT = Path("/home/antigravity/f1-channel-factory")
BASE = ROOT / "videos/V006_EP03_Max_Verstappen_400M_Ano"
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
        "c1_hook_salario",
        "Max Ferstápen ganha mais de 400 milhões de reais por ano na Fórmula Um, mas você sabe onde ele realmente gasta cada milhão? "
        "Segundo a Forbes, o piloto holandês embolsou cerca de 76 milhões de dólares em uma única temporada pela Red Bull, superando até Luís Hêmilton na Ferrari. "
        "Com esse dinheiro, ele comprou um jato particular de 50 milhões de dólares, um superiate italiano de 15 milhões e hipercarros que quase ninguém no planeta consegue sequer encomendar. "
        "Só que existe um detalhe que buga a cabeça do padóque inteiro: apesar de morar em Mônaco e acumular um patrimônio estimado entre 200 e 250 milhões de dólares antes mesmo dos 30 anos, Ferstápen detesta festas de celebridade e prefere passar a madrugada de camiseta básica jogando simulador no quarto. "
        "Nos próximos minutos, você vai ver a conta real, sem exageros e baseada em números verificados, de onde entra e para onde vai cada milhão do tetracampeão mundial. "
        "O motor financeiro de Max Ferstápen começa no contrato histórico assinado com a Red Bull até 2028. Segundo o levantamento da Forbes divulgado no fim de 2025, foram 65 milhões de dólares de salário base somados a 11 milhões em bônus de desempenho, totalizando 76 milhões de dólares em um único ano. "
        "E tem um dado curioso de bastidor que os executivos da Red Bull adoram lembrar: mesmo ganhando mais que Luís Hêmilton na Ferrari, Ferstápen saiu muito mais barato por ponto conquistado na pista. Enquanto a Ferrari pagou cerca de 451 mil dólares por cada ponto de Hêmilton, a Red Bull pagou cerca de 180 mil dólares por ponto de Ferstápen."
    ),
    (
        "c2_monaco_contrato",
        "Mas o grande multiplicador da fortuna de Max não está apenas no contrato com a Red Bull. Está no endereço onde ele dorme. "
        "Desde os 18 anos, logo após estrear na Fórmula Um, Ferstápen se mudou para Mônaco, vivendo em um apartamento de luxo no bairro de Fontvieille com vista para o Mar Mediterrâneo. "
        "E aqui vale uma correção importante que muitos vídeos erram: cidadãos franceses nascidos em Mônaco ainda pagam imposto para a França. Mas como Max é cidadão holandês residente no Principado, ele paga literalmente zero por cento de imposto de renda sobre o salário de 76 milhões de dólares. Na prática, morar em Mônaco deixa dezenas de milhões de dólares extras no bolso dele todos os anos. "
        "Além do salário da Red Bull, Max construiu um ecossistema comercial próprio muito enxuto, mas extremamente lucrativo. Ele não aceita dezenas de propagandas aleatórias: foca em parcerias globais pesadas como Heineken, I Ei Esportes e TAG Heuer, além da própria loja oficial que vende bonés e roupas para uma legião laranja de fãs pelo mundo. "
        "E dentro da própria Red Bull, esse peso financeiro se traduziu em poder político. O contrato dele até 2028 inclui cláusulas de desempenho que sempre mantiveram rivais como Mercedes e Éston Mártin de olho, prontas para cobrir qualquer cheque caso o carro da Red Bull perdesse competitividade."
    ),
    (
        "c3_jato_falcon8x",
        "Agora vamos para onde o dinheiro realmente sai da conta. O maior gasto individual da vida de Max Ferstápen não tem quatro rodas: tem três turbinas. "
        "Em 2020, ele havia comprado um Dassault Falcon 900 E Xis usado, avaliado em cerca de 15 milhões de dólares, que antes pertencia ao bilionário Richard Branson, dono do grupo Virgin. Aquele avião já tinha interior reformado em madeira escura e levava Max para as corridas na Europa, muitas vezes dando carona para amigos do grid como Lando Norris e Daniel Ricciardo. "
        "Mas em fevereiro de 2025, Ferstápen deu um salto brutal: colocou o jato antigo no mercado e comprou um Dassault Falcon 8 Xis, modelo 2022, com matrícula holandesa que termina em U Tê Éle — referência direta ao lema dele, Unleash the Lion. "
        "O novo jato é avaliado em cerca de 50 milhões de dólares, quase 300 milhões de reais na cotação atual. O grande diferencial dele é a autonomia: quase 12 mil quilômetros sem escalas. Isso permite que Ferstápen voe direto da Europa para o Japão, para os Estados Unidos ou para o Brasil sem precisar parar para reabastecer, economizando horas preciosas de desgaste físico em um calendário exaustivo de 24 corridas. "
        "Só que manter uma máquina dessas no ar custa uma pequena fortuna. Segundo a revista Business Insider, operar ou fretar um Falcon 8 Xis custa na faixa de 14 mil dólares por hora de voo, além de milhões por ano com tripulação, hangar, seguro e manutenção. Mesmo assim, para Max, o avião nunca foi ostentação: é ferramenta de trabalho para passar mais tempo em casa."
    ),
    (
        "c4_iate_garagem_brasil",
        "No mesmo início de 2025, depois de dois anos de espera no estaleiro italiano Overmarine, em Viareggio, Ferstápen recebeu seu primeiro superiate: um Mangusta GranSport 33, também batizado de Unleash the Lion. "
        "São 33 metros de comprimento, quatro motores Volvo Penta capazes de levá-lo a 25 nós, espaço para 12 convidados em cinco cabines e cinco tripulantes fixos. O valor estimado gira em torno de 15 milhões de dólares, com manutenção anual acima de um milhão de dólares por ano, especialmente quando atraca no porto de Mônaco durante o Grande Prêmio. "
        "O detalhe mais interessante? Comparado aos megaiates de 80 ou 100 metros de bilionários do padóque, o barco de Max é o menor da linha GranSport — esportivo, rápido e discreto, exatamente como ele prefere. "
        "Na garagem, o mesmo critério de quem realmente ama engenharia: um hipercarro Éston Mártin Valquíria de cerca de 3 milhões de dólares, desenhado por Êidrian Níui, uma raríssima Ferrari Monza Esse Pê Dois de quase 2 milhões de dólares e um Porsche 911 Gê Tê Três Erre Esse. "
        "E parte dessa rotina fora das pistas tem uma conexão direta com o Brasil. Relacionando-se com Kelly Piquet, filha do tricampeão Nelson Piquet, Max passa férias e feriados no Brasil com frequência, circulando de forma muito mais reservada do que o padrão de celebridades de Hollywood, longe de holofotes desnecessários."
    ),
    (
        "c5_simulador_posto_cta",
        "Mas onde Max Ferstápen realmente investe sua energia — e boa parte do seu dinheiro — é em uma única obsessão: corrida. "
        "Ele montou sua própria operação profissional no automobilismo real, a Ferstápen ponto com Racing, colocando carros de Gê Tê Três nas pistas da Europa e criando uma ponte real para jovens talentos vindos direto do automobilismo virtual. "
        "E dentro do apartamento em Mônaco, o lugar favorito dele não é uma adega nem uma sala de festas: é o simulador de alto nível ligado à equipe virtual Team Redline. Max já venceu corridas virtuais de 24 horas no iRacing na madrugada da mesma semana em que ganhou Grandes Prêmios reais de Fórmula Um. Para ele, o dinheiro serve para comprar tempo livre, e o tempo livre serve para pilotar. "
        "E quando você olha para a infância dele, tudo faz sentido. Em 2012, quando Max tinha apenas 15 anos, ele cometeu um erro bobo tentando uma ultrapassagem precipitada em uma corrida de kart em Sarno, na Itália. Furioso, o pai, Jos Ferstápen, o deixou em um posto de gasolina na beira da estrada e ficou uma semana inteira sem falar com o filho. "
        "Aquele método extremo, que o próprio Max confirmou anos depois, forjou um piloto frio, direto ao ponto e completamente imune ao brilho artificial da Fórmula Um. Hoje, com um patrimônio acima de 200 milhões de dólares antes dos 30 anos, Max Ferstápen gasta milhões em eficiência — jato, barco e carros de engenharia pura — enquanto continua vivendo com a simplicidade de quem só pensa na próxima volta rápida. "
        "E você: se ganhasse 400 milhões de reais por ano na Fórmula Um, viveria focado no simulador como Ferstápen ou no luxo total das celebridades? Escreve nos comentários, e se inscreve no Sob a Viseira para o próximo bastidor milionário da Fórmula Um."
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
            subprocess.run([
                "ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(pcm),
                "-af", "silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,apad=pad_dur=0.35,loudnorm=I=-16:TP=-1.5:LRA=6",
                "-ar", "48000", "-ac", "2", str(wav)
            ], check=True, stderr=subprocess.DEVNULL)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(wav)]).decode().strip())
        print(f"[BLOCK OK] {name} | {dur:.2f}s", flush=True)
        wavs.append(wav)

    concat_txt = AUD / "_concat.txt"
    concat_txt.write_text("\n".join(f"file '{w}'" for w in wavs), encoding="utf-8")
    voice_full = AUD / "voice_ep03_smooth.wav"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", str(voice_full)], check=True, stderr=subprocess.DEVNULL)
    vdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice_full)]).decode().strip())

    master = AUD / "ep03_master_mix.wav"
    fc = (
        f"[1:a]aloop=loop=-1:size=2e+09,atrim=duration={vdur + 0.8:.2f},asetpts=PTS-STARTPTS,"
        f"volume=0.13,afade=t=in:st=0:d=1.5,afade=t=out:st={vdur - 1.5:.2f}:d=2.2[bg];"
        f"[0:a]apad=pad_dur=0.8[v];"
        f"[v][bg]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.3:LRA=5[out]"
    )
    subprocess.run(["ffmpeg", "-y", "-i", str(voice_full), "-i", str(BGM), "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(master)], check=True, stderr=subprocess.DEVNULL)
    mdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(master)]).decode().strip())
    print(f"[MASTER OK] {master.name} | dur={mdur:.2f}s ({mdur/60:.2f} min)", flush=True)

    from faster_whisper import WhisperModel
    raw_pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(voice_full), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
    model = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=2)
    segs_iter, _ = model.transcribe(np.frombuffer(raw_pcm, dtype=np.float32), language="pt", beam_size=1, word_timestamps=True)
    segs, words = [], []
    for s in segs_iter:
        segs.append({"start": round(float(s.start), 2), "end": round(float(s.end), 2), "text": s.text.strip()})
        for w in (s.words or []):
            words.append({"start": round(float(w.start), 3), "end": round(float(w.end), 3), "word": w.word.strip()})
    (AUD / "whisper_ep03_segments.json").write_text(json.dumps(segs, ensure_ascii=False, indent=2), encoding="utf-8")
    (AUD / "whisper_ep03_words.json").write_text(json.dumps({"segments": segs, "words": words}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[WHISPER OK] {len(segs)} segments | {len(words)} words | end={segs[-1]['end']:.2f}s", flush=True)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""EP04 Audio Pipeline — Gemini 3.8 Flash TTS (Algenib, pure PT-BR text ONLY) + Faster-Whisper Exact Sync."""
import base64
import json
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path("/home/antigravity/f1-channel-factory")
BASE = ROOT / "videos/V007_EP04_Hamilton_Ferrari_100M"
AUD = BASE / "02_roteiro_e_audio"
AUD.mkdir(parents=True, exist_ok=True)
BGM = ROOT / "videos/V004_EP01_Brawn_GP_2009_1_Libra/02_roteiro_e_audio/ep01_bgm_bed.wav"

VOICE = "Algenib"
MODEL = "gemini-3.8-flash-tts"

# ANTI-HOOK-LEAK 30s OPENING: Zero "Nos próximos minutos você vai ver...".
# Straight into the US$ 7B NYSE shock on Feb 1, 2024 and into the real story by 0:12!
# Every named personality has a verified real portrait in 03_assets_e_qa/people/:
# Lewis Hamilton, John Elkann, Frédéric Vasseur, Toto Wolff, Charles Leclerc,
# Michael Schumacher, Enzo Ferrari, Brad Pitt.
BLOCKS = [
    (
        "c1_hook_7bi_wallstreet",
        "Primeiro de fevereiro de 2024. Sem dar uma única volta de Ferrari, sem vestir o macacão vermelho e sem sequer pisar na pista de Fiorano, Luís Rêmilton fez a Ferrari ganhar sete bilhões de dólares em um único dia na Bolsa de Nova Iorque. "
        "Naquele dia, quando o comunicado oficial caiu no mercado, as ações da escuderia saltaram quase dez por cento em poucas horas. A empresa passou de cerca de sessenta e dois bilhões para quase setenta bilhões de dólares em valor de mercado antes mesmo do almoço em Maranello. "
        "Pensa na loucura dessa conta: muita gente no padóque chamou de loucura a Ferrari montar um pacote de cem milhões de dólares para um piloto de quarenta anos. Só que, na planilha fria de Wall Street, o contrato de Rêmilton se pagou setenta vezes antes mesmo de o motor ligar. "
        "Em março de 2026, um levantamento da Sportico confirmou o marco histórico: Luís Rêmilton se tornou o primeiro piloto de Fórmula Um da história a faturar cem milhões de dólares em uma única temporada, somando o pacote da Ferrari e seus contratos comerciais globais. "
        "Na carreira inteira, ele já ultrapassou a marca de oitocentos e oitenta milhões de dólares em ganhos acumulados. Mais do que um piloto, a Ferrari não contratou apenas um heptacampeão: ela comprou a marca pessoal mais poderosa do automobilismo mundial."
    ),
    (
        "c2_bastidores_contrato_elkann",
        "Mas como esse golpe de mestre saiu do papel sem vazar até o último minuto? Tudo começou longe das câmeras, em uma negociação direta liderada por dois homens: o presidente da Ferrari, Djón Élkann, e o chefe de equipe, Frederic Vassêr. "
        "Na Mercedes, o chefe de equipe Toto Vólf tinha dado a Rêmilton apenas um contrato curto de um ano mais opção, porque não queria bloquear a ascensão de jovens talentos da academia alemã. E pior: a Mercedes recusou o pedido de Rêmilton por um contrato de embaixador vitalício depois da aposentadoria. "
        "Foi exatamente nessa fresta que Djón Élkann entrou com o cheque que mudou a Fórmula Um. Segundo os levantamentos da Forbes e da imprensa especializada europeia, o pacote de Rêmilton em Maranello gira em torno de setenta milhões de dólares por temporada entre salário fixo e bônus de desempenho. "
        "Só que o verdadeiro segredo nunca esteve apenas no holerite da pista. Élkann e a holding Éxor ofereceram o que Toto Vólf negou: um plano de longo prazo fora do cockpit, apoio institucional milionário à fundação Mission Quarenta e Quatro e liberdade total para Rêmilton manter seus gigantescos patrocinadores pessoais. "
        "Para Frederic Vassêr, que já havia trabalhado com Rêmilton lá atrás na Fórmula Três e na Gê Pê Dois, trazer o britânico significava injetar na garagem vermelha a mentalidade de quem venceu cento e cinco Grandes Prêmios, cento e quatro pole positions e duzentos e dois pódios."
    ),
    (
        "c3_pista_2025_leclerc_schumacher",
        "Só que a Fórmula Um não perdoa propaganda bonita quando a luz vermelha apaga. Quando Rêmilton acelerou em Fiorano diante de uma multidão de tifósi na neblina italiana, a expectativa era repetir o milagre que Máicol Chumáquer construiu no fim dos anos noventa. "
        "Chumáquer chegou a Maranello em 1996 e precisou de cinco temporadas inteiras de reconstrução até levantar o primeiro título vermelho em 2000, inaugurando a era mais dominante da história da escuderia. "
        "Com Rêmilton, a realidade do cronômetro em 2025 foi bem mais dura do que o conto de fadas dos jornais. Do outro lado da garagem estava Chárles Leclérc, cria da casa, velocíssimo em classificação e totalmente adaptado ao DNA arisco do carro italiano. "
        "Mesmo brilhando em momentos pontuais como a vitória na corrida sprint da China, Rêmilton sofreu para extrair ritmo constante em voltas lançadas e viu Leclérc terminar à frente na maior parte da temporada, sem conseguir subir ao pódio nos Grandes Prêmios principais do primeiro ano. "
        "Aí veio a pergunta que dominou os programas de TV na Europa: a Ferrari rasgou dinheiro? Olhando apenas a tabela de pontos de 2025, o custo por ponto foi altíssimo. Mas quando você abre o balanço financeiro de Maranello, descobre por que nenhum acionista reclamou. "
        "A Ferrari não vende apenas tempo de volta: ela vende desejo. Em 2025, mesmo sem o título na pista, o apelo global de ver o nome Rêmilton estampado no carro vermelho turbinou contratos de patrocínio, licenciamentos de moda e listas de espera de carros de rua de mais de dois anos."
    ),
    (
        "c4_imperio_hollywood_f1movie",
        "E existe uma segunda camada que explica por que cem milhões de dólares por ano fazem sentido para um atleta que já beira o meio bilhão de dólares de patrimônio líquido — mais de dois bilhões e meio de reais. "
        "Diferente dos pilotos que dependem cem por cento do salário da equipe, Rêmilton construiu um império paralelo que fatura de vinte a trinta milhões de dólares extras todos os anos fora da pista. Ele é rosto global de marcas de luxo, moda e tecnologia que a Fórmula Um tradicional jamais alcançava sozinha. "
        "O exemplo mais impressionante disso está em Hollywood. Rêmilton fundou sua própria produtora, a Dón Apólo Filmes, e atuou como coprodutor executivo do filme F1, a superprodução da Apple estrelada por Bréd Pít, gravada dentro dos paddocks reais durante finais de semana de corrida. "
        "Enquanto outros pilotos entram no motorhome para olhar telemetria e voltam para o hotel, Rêmilton revisava roteiros com executivos de cinema, negociava autenticidade das cenas de pilotagem em Silverstone e transformava a própria imagem em propriedade intelectual global. "
        "É por isso que o fundador da marca, Enzo Ferrari, dizia décadas atrás que a escuderia vende sonhos sobre quatro rodas. No século vinte e um, ninguém no grid traduz o peso cultural da Ferrari para fora da bolha do automobilismo como Luís Rêmilton."
    ),
    (
        "c5_reviravolta_garagem_f40_cta",
        "Mas o detalhe mais surpreendente sobre como Luís Rêmilton lida com toda essa fortuna aconteceu longe das bolsas de valores e pegou até os fãs mais antigos de surpresa. "
        "Durante mais de uma década, ele montou uma das garagens mais insanas e caras do planeta, avaliada em mais de trinta milhões de dólares. Tinha uma Pagani Zonda exclusiva pintada de roxo feita sob medida, uma raríssima McLaren F1 vendida depois por mais de quinze milhões de dólares, uma Ferrari LaFerrari e um Mercedes A Eme Gê One. "
        "Nos céus, ele também voava em um jato particular Bombardier Challenger seiscentos e cinco pintado de vermelho vinho. Só que, primeiro, ele vendeu o jato em 2019 para reduzir sua pegada ambiental. "
        "E então veio a bomba em setembro de 2025, antes do Grande Prêmio do Azerbaijão, em Baku: Rêmilton revelou em entrevista que vendeu simplesmente todos os carros da sua coleção. Sem exceção. O piloto mais bem pago da história da Ferrari não tem mais nenhum hipercarro parado na garagem e passou a investir o dinheiro em obras de arte. "
        "Quando perguntaram se existia apenas um automóvel no mundo capaz de fazê-lo mudar de ideia, a resposta foi imediata: uma Ferrari F40 clássica. Porque, segundo ele mesmo disse, a F40 não é só um carro — é uma obra de arte. "
        "De filho de um trabalhador de Stevenage que acumulou vários empregos para pagar o kart até o primeiro piloto de cem milhões de dólares da Fórmula Um, a aposta da Ferrari nunca foi sobre uma única temporada. Foi sobre unir o maior campeão da era moderna à marca mais mítica do esporte. "
        "E para você: pagar cem milhões de dólares para Luís Rêmilton foi o maior golpe de marketing da história da Ferrari ou um erro esportivo caro demais? Deixa sua opinião nos comentários e se inscreve no Sob a Viseira para o próximo dossiê milionário da Fórmula Um."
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
        payload = {
            "contents": [{"parts": [{"text": text}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
            },
        }
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as resp:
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
    voice_full = AUD / "voice_ep04_g38.wav"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", str(voice_full)], check=True, stderr=subprocess.DEVNULL)
    vdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice_full)]).decode().strip())

    master = AUD / "ep04_master_mix.wav"
    fc = (
        f"[1:a]aloop=loop=-1:size=2e+09,atrim=duration={vdur + 0.8:.2f},asetpts=PTS-STARTPTS,"
        f"volume=0.13,afade=t=in:st=0:d=1.5,afade=t=out:st={vdur - 1.5:.2f}:d=2.2[bg];"
        f"[0:a]apad=pad_dur=0.8[v];"
        f"[v][bg]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.3:LRA=5[out]"
    )
    subprocess.run(["ffmpeg", "-y", "-i", str(voice_full), "-i", str(BGM), "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(master)], check=True, stderr=subprocess.DEVNULL)
    mdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(master)]).decode().strip())
    print(f"[EP04 MASTER AUDIO READY] {master.name} | {mdur:.2f}s ({int(mdur//60)}m{int(mdur%60):02d}s)", flush=True)

    # Faster-Whisper word-level alignment + ZERO prompt-leakage assert
    from faster_whisper import WhisperModel
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = wm.transcribe(str(voice_full), language="pt", word_timestamps=True)
    seg_list, words = [], []
    for s in segs:
        seg_list.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip()})
        for w in (s.words or []):
            words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
    (AUD / "whisper_ep04_segments.json").write_text(json.dumps(seg_list, ensure_ascii=False, indent=2), encoding="utf-8")
    (AUD / "whisper_ep04_words.json").write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")

    # Automated prompt-leakage assert
    full_tx = " ".join(s["text"].lower() for s in seg_list)
    for bad in ["narre em português", "documentário investigativo", "dicção 100%", "sem sotaque"]:
        assert bad not in full_tx, f"PROMPT LEAK DETECTED: {bad}"
    print(f"[WHISPER OK] {len(seg_list)} segments | {len(words)} words | ZERO prompt leak!", flush=True)
    for s in seg_list[:5]:
        print(f"  {s['start']:6.2f}s -> {s['end']:6.2f}s | {s['text']}")


if __name__ == "__main__":
    main()

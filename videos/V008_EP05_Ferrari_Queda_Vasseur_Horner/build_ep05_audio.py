#!/usr/bin/env python3
"""EP05 Audio Pipeline — Gemini 3.8 Flash TTS (Algenib, pure PT-BR text ONLY) + Faster-Whisper Exact Sync."""
import base64
import json
import subprocess
import urllib.request
from pathlib import Path
import numpy as np

ROOT = Path("/home/antigravity/f1-channel-factory")
BASE = ROOT / "videos/V008_EP05_Ferrari_Queda_Vasseur_Horner"
AUD = BASE / "02_roteiro_e_audio"
AUD.mkdir(parents=True, exist_ok=True)
BGM = ROOT / "videos/V004_EP01_Brawn_GP_2009_1_Libra/02_roteiro_e_audio/ep01_bgm_bed.wav"

VOICE = "Algenib"
MODEL = "gemini-3.8-flash-tts"

# ANTI-HOOK-LEAK 0-30s: Straight into the Dec 14, 2026 resignation shock! ZERO summary.
# Every named personality has a verified real portrait in 03_assets_e_qa/people/:
# Frédéric Vasseur, Lewis Hamilton, Charles Leclerc, John Elkann, Christian Horner,
# Jean Todt, Stefano Domenicali, Maurizio Arrivabene, Mattia Binotto,
# Bernie Ecclestone, Andrea Stella, Michael Schumacher.
BLOCKS = [
    (
        "c1_hook_queda_vasseur",
        "Quatorze de dezembro de 2026. Apenas uma semana depois da bandeirada final em Abu Dábi, a Ferrari soltou um comunicado que congelou o padóque inteiro: o chefe de equipe Frederic Vassêr pediu demissão com efeito imediato, alegando motivos pessoais. "
        "Na superfície, parecia uma saída amigável, até porque o presidente da Ferrari, Djón Élkann, apareceu pessoalmente ao lado de Vassêr para falar com a fábrica em Maranello. Só que por trás das cortinas, o número é brutal: com a saída de Vassêr, a Ferrari completou dezoito anos seguidos sem conquistar um único título mundial e chegou ao sexto executivo no comando da equipe desde 2008. "
        "Para para pensar nessa estatística insana: Vassêr não fracassou como um amador. Em quatro temporadas, ele venceu oito Grandes Prêmios, foi vice-campeão de construtores duas vezes — em 2024 por apenas quatorze pontos e novamente em 2026 com quinhentos e quarenta e cinco pontos — e ainda conseguiu a contratação do século trazendo Luís Rêmilton. "
        "Mesmo assim, ele não aguentou encarar uma quinta temporada na cadeira mais quente do automobilismo. Por que todo chefe que entra em Maranello acaba triturado antes de levantar o troféu?"
    ),
    (
        "c2_guerra_hamilton_leclerc_2026",
        "Para entender o que realmente quebrou Frederic Vassêr em 2026, basta olhar para dentro da própria garagem vermelha. No papel, juntar Luís Rêmilton e Chárles Leclérc era o time dos sonhos. Na pista, sob o novo regulamento técnico de 2026, o motor da Ferrari ficou atrás em potência pura frente à Mercedes e à Red Bull Ford. "
        "Sem o carro mais rápido para vencer todo domingo, a pressão explodiu entre os dois pilotos — que terminaram colados na tabela, com Rêmilton em quinto lugar e Leclérc em sexto. "
        "O primeiro grande estopim aconteceu no Grande Prêmio da Cidade do México: Rêmilton largou na pole, Leclérc partiu para cima roda com roda na curva quatro da primeira volta, os dois saíram da pista, Leclérc tomou cinco segundos de punição e a Ferrari jogou no lixo uma possível dobradinha. "
        "Depois de reuniões tensas para limpar o ar em Maranello, veio o golpe de misericórdia no Grande Prêmio de Las Vegas: Rêmilton e Leclérc voltaram a se tocar na pista. Pela primeira vez em quatro anos, Vassêr perdeu a calma diante das câmeras e chamou a atitude dos dois pilotos de inaceitável e falta de respeito com a equipe. "
        "Horas depois da demissão, o antigo chefão da Fórmula Um, Bérni Éclestône, jogou ainda mais gasolina na fogueira, afirmando que já havia avisado Vassêr de que a rivalidade entre Rêmilton e Leclérc acabaria minando a autoridade dele dentro da escuderia."
    ),
    (
        "c3_porta_giratoria_18_anos",
        "Só que culpar apenas Rêmilton, Leclérc ou o motor de 2026 esconde a verdade muito maior sobre a Ferrari. A queda de Vassêr não foi um acidente isolado — foi apenas o capítulo mais recente de uma porta giratória que já dura quase duas décadas. "
        "O último chefe que realmente mandou em Maranello foi Djan Tód, que ficou quatorze anos no cargo, de 1993 a 2007. Quando Tód chegou, recebeu autonomia total para blindar a fábrica da política italiana e construir a dinastia histórica de Máicol Chumáquer, encerrada com o título de pilotos de 2007. "
        "Desde que Djan Tód saiu, olha o cemitério de carreiras que a cadeira da Ferrari produziu. Primeiro veio Estêfano Domenicáli, em 2008: ganhou o último título de construtores naquele ano, bateu na trave várias vezes e saiu desgastado em 2014. Em seguida, a Ferrari colocou um executivo de carros de rua que durou apenas oito meses no cargo antes de ser trocado no mesmo ano. "
        "Depois assumiu Maurício Arrivabêne, que levou a equipe a dois vice-campeonatos seguidos e acabou derrubado em uma guerra política interna em 2019. Quem ocupou a cadeira? O engenheiro-chefe Matía Binóto, que começou 2022 com o carro mais rápido do grid, sofreu com erros estratégicos em série e pediu demissão no fim daquele ano. "
        "Então chegou Frederic Vassêr em 2023 — o primeiro chefe trazido de fora da casa desde Djan Tód. Quatro anos depois, exatamente o mesmo destino. Cinco chefes permanentes em dezoito anos, e agora o CEO da montadora assumiu interinamente enquanto Maranello procura o próximo salvador."
    ),
    (
        "c4_horner_descartado_sucessores",
        "E não deu nem duas horas após o anúncio da saída de Vassêr para um nome incendiar a internet no mundo inteiro: Crístian Hórner. Fora da Red Bull desde meados de 2025, Hórner já havia admitido que chefiar a Ferrari seria um emprego dos sonhos. "
        "O ex-piloto e comentarista britânico chegou a revelar que mandou uma mensagem de WhatsApp para Hórner dizendo para ele ir com tudo — e recebeu dois riscos azuis na hora, sem resposta. "
        "Só que nos bastidores de Maranello, a imprensa italiana revelou uma bomba ainda maior: a Ferrari já teria descartado Crístian Hórner. E o motivo explica exatamente a maldição da escuderia. "
        "Hórner nunca aceita ser apenas um funcionário obediente: ele exige poder absoluto sobre toda a operação esportiva e até participação societária no projeto — exatamente o tipo de autonomia que Djón Élkann e a cúpula corporativa da Ferrari se recusam a entregar. Além disso, colocar Hórner para chefiar Luís Rêmilton depois de anos de guerra aberta entre Mercedes e Red Bull seria jogar fósforo em um barril de pólvora. "
        "Com Hórner fora de cena, o radar de Maranello virou para nomes que já conhecem o DNA da casa: o comandante da equipe Ferrari de resistência que venceu três vezes seguidas as 24 Horas de Le Mans, ex-diretores da academia de pilotos que formaram Leclérc e até o sonho quase impossível de tirar Andréa Estéla, hoje chefe campeão na McLaren, que trabalhou na Ferrari na era Chumáquer."
    ),
    (
        "c5_veredito_maldicao_cta",
        "No fim das contas, a queda de Frederic Vassêr expõe a contradição que paralisa a maior marca do automobilismo mundial há dezoito anos. Na Fórmula Um moderna, dinastias não nascem de demissões a cada três ou quatro temporadas. "
        "A Red Bull deu vinte anos de estabilidade a Crístian Hórner. A Mercedes sustentou sua liderança por mais de uma década até voltar a vencer o mundial em 2026. Até a própria Ferrari só dominou o planeta quando deu carta branca absoluta a Djan Tód nos anos noventa e esperou cinco anos inteiros até o primeiro título. "
        "Enquanto Maranello continuar trocando o comandante toda vez que a pressão da imprensa italiana aperta ou que dois pilotos estrelados colidem na pista, qualquer gênio que sentar naquela cadeira vai começar o trabalho com o relógio correndo contra si — e com Rêmilton perdendo justamente o maior aliado que o convenceu a vestir vermelho. "
        "Agora eu quero saber a sua opinião: quem deveria assumir o comando da Ferrari para 2027 — a equipe errou ao descartar Crístian Hórner ou o problema real está na diretoria de Maranello? Escreve aqui nos comentários e se inscreve no Sob a Viseira para os próximos bastidores da Fórmula Um."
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
        if not wav.exists() or wav.stat().st_size < 50_000:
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
    voice_full = AUD / "voice_ep05_g38.wav"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", str(voice_full)], check=True, stderr=subprocess.DEVNULL)
    vdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice_full)]).decode().strip())

    master = AUD / "ep05_master_mix.wav"
    fc = (
        f"[1:a]aloop=loop=-1:size=2e+09,atrim=duration={vdur + 0.8:.2f},asetpts=PTS-STARTPTS,"
        f"volume=0.13,afade=t=in:st=0:d=1.5,afade=t=out:st={vdur - 1.5:.2f}:d=2.2[bg];"
        f"[0:a]apad=pad_dur=0.8[v];"
        f"[v][bg]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.3:LRA=5[out]"
    )
    subprocess.run(["ffmpeg", "-y", "-i", str(voice_full), "-i", str(BGM), "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(master)], check=True, stderr=subprocess.DEVNULL)
    mdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(master)]).decode().strip())
    print(f"[EP05 MASTER AUDIO READY] {master.name} | {mdur:.2f}s ({int(mdur//60)}m{int(mdur%60):02d}s)", flush=True)

    # Faster-Whisper exact alignment via ffmpeg -> np.float32
    raw = subprocess.check_output(["ffmpeg", "-y", "-i", str(voice_full), "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:1"], stderr=subprocess.DEVNULL)
    audio_np = np.frombuffer(raw, dtype=np.float32)
    from faster_whisper import WhisperModel
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = wm.transcribe(audio_np, language="pt", word_timestamps=True)
    seg_list, words = [], []
    for s in segs:
        seg_list.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip()})
        for w in (s.words or []):
            words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
    (AUD / "whisper_ep05_segments.json").write_text(json.dumps(seg_list, ensure_ascii=False, indent=2), encoding="utf-8")
    (AUD / "whisper_ep05_words.json").write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")

    full_tx = " ".join(s["text"].lower() for s in seg_list)
    for bad in ["narre em português", "documentário investigativo", "dicção 100%", "sem sotaque"]:
        assert bad not in full_tx, f"PROMPT LEAK DETECTED: {bad}"
    print(f"[WHISPER OK] {len(seg_list)} segments | {len(words)} words | ZERO prompt leak!", flush=True)
    for s in seg_list:
        print(f"  {s['start']:6.2f}s -> {s['end']:6.2f}s | {s['text']}")


if __name__ == "__main__":
    main()

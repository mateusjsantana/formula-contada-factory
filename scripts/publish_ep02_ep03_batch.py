#!/usr/bin/env python3
"""
Sob a Viseira (@sobaviseira) — Batch Fix EP01 + Scheduled Upload EP02 & EP03 (16:9 + Shorts)
Sobe tudo como `private` com `publishAt` agendado nos melhores horários de Brasília (UTC-3).
Salva log idempotente em brand/analytics/youtube_upload_log.json para nunca duplicar vídeos.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

ROOT = Path("/home/antigravity/f1-channel-factory")
sys.path.insert(0, str(ROOT / "scripts"))
from yt_auth import load_creds

LOG_PATH = ROOT / "brand/analytics/youtube_upload_log.json"
CHUNK_SIZE = 8 * 1024 * 1024

EP02_DIR = ROOT / "videos/V005_EP02_Lawrence_Stroll_Bilhoes_F1"
EP03_DIR = ROOT / "videos/V006_EP03_Max_Verstappen_400M_Ano"

JOBS = [
    {
        "key": "ep02_master_16x9",
        "video": EP02_DIR / "04_entregaveis_16x9/EP02_Lawrence_Stroll_Bilhoes_F1_EstiloC_16x9.mp4",
        "thumbnail": EP02_DIR / "04_entregaveis_16x9/EP02_thumbnail_1280x720.png",
        "title": "Quanto o Pai de Stroll Gastou na F1?",
        "publishAt": "2026-12-12T21:00:00Z",  # Sábado 12/12 18:00 BRT
        "brt_label": "Sábado 12/12 às 18:00 BRT",
        "tags": [
            "lawrence stroll", "lance stroll", "aston martin f1", "quanto custa f1",
            "adrian newey aston martin", "fernando alonso aston martin",
            "force india 90 milhoes", "superiate faith lawrence stroll",
            "bilionarios formula 1", "bastidores formula 1", "sob a viseira",
            "documentario formula 1",
        ],
        "description": (
            "Todo mundo na internet faz a mesma piada: que Lawrence Stroll queimou uma fortuna sem fundo "
            "só para bancar o hobby do filho Lance Stroll na Fórmula 1. Mas quando você abre os balanços "
            "oficiais do UK Companies House e da Forbes, descobre a virada que quase ninguém contou.\n\n"
            "Neste documentário do Sob a Viseira, abrimos a conta real dos bastidores bilionários da Aston Martin F1: "
            "dos US$ 80 milhões na base e na Williams, passando pelo superiate Faith de US$ 200 milhões, "
            "a compra cirúrgica da Force India falida por £90 milhões (6 meses antes de Drive to Survive), "
            "a fábrica de £200 milhões em Silverstone e a contratação de Adrian Newey, até a valorização de "
            "US$ 3,2 bilhões que aumentou a fortuna pessoal de Stroll em mais de US$ 1,4 bilhão.\n\n"
            "⏱️ Capítulos:\n"
            "00:00 Quanto o Pai de Stroll Realmente Gastou na F1?\n"
            "00:57 A Fortuna na Moda e o Superiate de US$ 200 Milhões\n"
            "02:04 Os US$ 80 Milhões para Colocar Lance na F1\n"
            "03:00 O Golpe de £90M na Force India (Antes da Netflix)\n"
            "04:03 Fábrica de £200M, Alonso e Adrian Newey\n"
            "05:06 A Virada Bilionária: De £90M para US$ 3,2 Bilhões\n\n"
            "Você acha que Lawrence Stroll vai finalmente conquistar um título mundial com Adrian Newey e "
            "Fernando Alonso, ou manter o filho no carro vai custar esse sonho? Escreve nos comentários!\n\n"
            "#Formula1 #LawrenceStroll #AstonMartinF1 #F1 #SobAViseira"
        ),
    },
    {
        "key": "ep03_master_16x9",
        "video": EP03_DIR / "04_entregaveis_16x9/EP03_Max_Verstappen_400M_Ano_EstiloC_16x9.mp4",
        "thumbnail": EP03_DIR / "04_entregaveis_16x9/EP03_thumbnail_1280x720.png",
        "title": "Como Verstappen Gasta R$ 400M por Ano",
        "publishAt": "2026-12-13T21:00:00Z",  # Domingo 13/12 18:00 BRT
        "brt_label": "Domingo 13/12 às 18:00 BRT",
        "tags": [
            "max verstappen", "como verstappen gasta dinheiro", "salario max verstappen",
            "fortuna max verstappen", "jato max verstappen", "falcon 8x verstappen",
            "iate max verstappen", "unleash the lion mangusta", "verstappen monaco imposto",
            "red bull racing", "formula 1 bastidores", "f1 2025", "f1 2026", "sob a viseira",
        ],
        "description": (
            "Max Verstappen ganha cerca de US$ 76 milhões por ano na Fórmula 1 — mais de R$ 400 milhões "
            "por temporada segundo a Forbes —, mas onde realmente vai cada milhão do tetracampeão mundial?\n\n"
            "Neste episódio do Sob a Viseira, abrimos a conta real, baseada em números verificados: do contrato "
            "com a Red Bull até 2028 e a residência fiscal de 0% de imposto em Mônaco, ao novo jato particular "
            "Dassault Falcon 8X de US$ 50 milhões, o superiate italiano Mangusta GranSport 33 Unleash the Lion, "
            "a garagem de hipercarros, a própria equipe de GT3 e o episódio de 2012 em Sarno que explica por que "
            "ele prefere o simulador às festas de celebridade.\n\n"
            "📊 Fontes verificadas: Forbes (Highest-Paid F1 Drivers 2025), Business Insider, Overmarine / Mangusta, "
            "registros de aviação PH-UTL e entrevistas oficiais.\n\n"
            "⏱️ Capítulos:\n"
            "00:00 O Piloto de R$ 400 Milhões por Ano\n"
            "01:05 O Salário na Red Bull e o Custo por Ponto (vs Hamilton)\n"
            "01:50 Por Que Verstappen Paga 0% de Imposto em Mônaco\n"
            "03:23 O Novo Jato Falcon 8X de US$ 50 Milhões\n"
            "05:01 O Superiate Unleash the Lion e a Garagem em Mônaco\n"
            "06:30 Equipe de GT3, Simulador e o Posto de Gasolina em 2012\n"
            "07:55 O Patrimônio de US$ 250M aos 28 Anos\n\n"
            "💬 Comente abaixo: se você ganhasse R$ 400 milhões por ano na F1, viveria focado no simulador "
            "como Verstappen ou no luxo das celebridades?\n\n"
            "#Formula1 #MaxVerstappen #F1 #RedBullRacing #SobAViseira"
        ),
    },
    {
        "key": "ep02_short01",
        "video": EP02_DIR / "05_shorts_9x16/EP02_Short01_Quanto_Custou_Colocar_Stroll_na_F1_9x16.mp4",
        "thumbnail": None,
        "title": "Quanto Custou Colocar Stroll na F1?",
        "publishAt": "2026-12-12T15:00:00Z",  # Sábado 12/12 12:00 BRT
        "brt_label": "Sábado 12/12 às 12:00 BRT",
        "tags": ["shorts", "formula 1", "f1", "lance stroll", "lawrence stroll", "aston martin", "sob a viseira"],
        "description": (
            "Prema na F3, testes privados com carros antigos de F1 e estreia na Williams aos 18 anos: "
            "a conta passou de US$ 80 milhões — até Lawrence Stroll decidir comprar uma equipe inteira da Fórmula 1.\n\n"
            "▶ Assista ao documentário completo no canal Sob a Viseira!\n\n"
            "#shorts #formula1 #f1 #lancestroll #lawrencestroll #astonmartin #sobaviseira"
        ),
    },
    {
        "key": "ep02_short02",
        "video": EP02_DIR / "05_shorts_9x16/EP02_Short02_O_Iate_de_200M_de_Lawrence_Stroll_9x16.mp4",
        "thumbnail": None,
        "title": "O Iate de US$ 200M do Dono da Aston",
        "publishAt": "2026-12-12T23:30:00Z",  # Sábado 12/12 20:30 BRT
        "brt_label": "Sábado 12/12 às 20:30 BRT",
        "tags": ["shorts", "formula 1", "f1", "lawrence stroll", "superiate", "luxo", "aston martin", "sob a viseira"],
        "description": (
            "Tommy Hilfiger, Michael Kors, circuito próprio no Canadá, Ferrari 250 GTO e o superiate Faith "
            "de 80 metros avaliado em US$ 200 milhões — com manutenção anual de até US$ 20 milhões.\n\n"
            "▶ Assista ao documentário completo no canal Sob a Viseira!\n\n"
            "#shorts #formula1 #f1 #lawrencestroll #superiate #luxo #astonmartin #sobaviseira"
        ),
    },
    {
        "key": "ep02_short03",
        "video": EP02_DIR / "05_shorts_9x16/EP02_Short03_Como_90M_Viraram_3_2_Bilhoes_na_F1_9x16.mp4",
        "thumbnail": None,
        "title": "Como £90M Viraram US$ 3,2 Bi na F1",
        "publishAt": "2026-12-13T14:00:00Z",  # Domingo 13/12 11:00 BRT
        "brt_label": "Domingo 13/12 às 11:00 BRT",
        "tags": ["shorts", "formula 1", "f1", "aston martin", "lawrence stroll", "adrian newey", "sob a viseira"],
        "description": (
            "Todo mundo achou que Lawrence Stroll jogou dinheiro fora ao comprar a Force India falida por "
            "£90 milhões em 2018. Resultado: a Aston Martin F1 foi avaliada em US$ 3,2 bilhões pela Forbes — "
            "e a fortuna dele saltou de US$ 2,4B para US$ 3,8B.\n\n"
            "▶ Assista ao documentário completo no canal Sob a Viseira!\n\n"
            "#shorts #formula1 #f1 #astonmartin #lawrencestroll #adriannewey #sobaviseira"
        ),
    },
    {
        "key": "ep03_short01",
        "video": EP03_DIR / "05_shorts_9x16/EP03_Short01_O_Jato_de_50M_de_Max_Verstappen_9x16.mp4",
        "thumbnail": None,
        "title": "O Jato de US$ 50M de Max Verstappen",
        "publishAt": "2026-12-13T18:00:00Z",  # Domingo 13/12 15:00 BRT
        "brt_label": "Domingo 13/12 às 15:00 BRT",
        "tags": ["shorts", "formula 1", "max verstappen", "f1", "falcon 8x", "red bull", "sob a viseira"],
        "description": (
            "Em fevereiro de 2025, Max Verstappen trocou seu antigo Falcon 900EX por um Dassault Falcon 8X "
            "de US$ 50 milhões (quase R$ 270M) com alcance de 11.945 km sem escalas.\n\n"
            "▶ Assista ao documentário completo no canal Sob a Viseira!\n\n"
            "#shorts #formula1 #maxverstappen #f1 #sobaviseira"
        ),
    },
    {
        "key": "ep03_short02",
        "video": EP03_DIR / "05_shorts_9x16/EP03_Short02_Por_Que_Verstappen_Paga_Zero_Imposto_9x16.mp4",
        "thumbnail": None,
        "title": "Por Que Verstappen Paga 0% de Imposto",
        "publishAt": "2026-12-13T23:30:00Z",  # Domingo 13/12 20:30 BRT
        "brt_label": "Domingo 13/12 às 20:30 BRT",
        "tags": ["shorts", "formula 1", "max verstappen", "monaco", "f1", "sob a viseira"],
        "description": (
            "Ganhando US$ 76 milhões por ano segundo a Forbes, Max Verstappen vive legalmente em Fontvieille, "
            "Mônaco, onde estrangeiros não-franceses pagam 0% de imposto de renda pessoal.\n\n"
            "▶ Assista ao documentário completo no canal Sob a Viseira!\n\n"
            "#shorts #formula1 #maxverstappen #monaco #f1 #sobaviseira"
        ),
    },
    {
        "key": "ep03_short03",
        "video": EP03_DIR / "05_shorts_9x16/EP03_Short03_Em_2012_Jos_Deixou_Max_num_Posto_9x16.mp4",
        "thumbnail": None,
        "title": "Em 2012, Jos Deixou Max num Posto",
        "publishAt": "2026-12-14T15:00:00Z",  # Segunda 14/12 12:00 BRT
        "brt_label": "Segunda 14/12 às 12:00 BRT",
        "tags": ["shorts", "formula 1", "max verstappen", "jos verstappen", "f1", "sob a viseira"],
        "description": (
            "Em 2012, após uma batida no kart em Sarno, na Itália, Jos Verstappen deixou Max em um posto de "
            "gasolina na beira da estrada e ficou uma semana sem falar com o filho.\n\n"
            "▶ A história completa está no EP03 do Sob a Viseira!\n\n"
            "#shorts #formula1 #maxverstappen #f1 #sobaviseira"
        ),
    },
]


def load_log() -> dict:
    if LOG_PATH.exists():
        return json.loads(LOG_PATH.read_text(encoding="utf-8"))
    return {"ep01_fixed": False, "uploads": {}}


def save_log(data: dict) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def fix_ep01_language(yt, log: dict) -> None:
    if log.get("ep01_fixed"):
        print("[SKIP] EP01 idioma já corrigido para pt-BR.", flush=True)
        return
    vid = "BvkkoIGXLZQ"
    resp = yt.videos().list(part="snippet", id=vid).execute()
    sn = resp["items"][0]["snippet"]
    sn["defaultLanguage"] = "pt-BR"
    sn["defaultAudioLanguage"] = "pt-BR"
    yt.videos().update(part="snippet", body={"id": vid, "snippet": sn}).execute()
    log["ep01_fixed"] = True
    save_log(log)
    print(f"[OK] EP01 ({vid}) atualizado para defaultLanguage=pt-BR e defaultAudioLanguage=pt-BR!", flush=True)


def upload_one(yt, job: dict) -> dict:
    body = {
        "snippet": {
            "title": job["title"],
            "description": job["description"],
            "tags": job["tags"],
            "categoryId": "17",  # Sports (F1)
            "defaultLanguage": "pt-BR",
            "defaultAudioLanguage": "pt-BR",
        },
        "status": {
            "privacyStatus": "private",
            "publishAt": job["publishAt"],
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(str(job["video"]), mimetype="video/mp4", chunksize=CHUNK_SIZE, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"  -> {job['key']}: {int(status.progress() * 100)}%", flush=True)
    vid = resp["id"]
    thumb_status = "none"
    if job["thumbnail"] and job["thumbnail"].exists():
        try:
            yt.thumbnails().set(
                videoId=vid,
                media_body=MediaFileUpload(str(job["thumbnail"]), mimetype="image/png"),
            ).execute()
            thumb_status = "ok"
        except HttpError as e:
            thumb_status = f"error:{e.resp.status}"
            print(f"  [WARN] Thumbnail {job['key']} falhou ({e.resp.status}): {e}", flush=True)
    return {
        "video_id": vid,
        "url": f"https://studio.youtube.com/video/{vid}/edit",
        "title": job["title"],
        "privacyStatus": resp.get("status", {}).get("privacyStatus"),
        "publishAt": resp.get("status", {}).get("publishAt"),
        "brt_label": job["brt_label"],
        "thumbnail": thumb_status,
    }


def main() -> None:
    creds = load_creds()
    yt = build("youtube", "v3", credentials=creds)
    log = load_log()

    fix_ep01_language(yt, log)

    pending = []
    for job in JOBS:
        key = job["key"]
        if key in log["uploads"]:
            print(f"[SKIP] {key} já enviado -> {log['uploads'][key]['video_id']}", flush=True)
            continue
        print(f"[UPLOAD] {key} | {job['title']} | {job['brt_label']} ...", flush=True)
        try:
            res = upload_one(yt, job)
            log["uploads"][key] = res
            save_log(log)
            print(f"[DONE] {key} -> id={res['video_id']} | status={res['privacyStatus']} | publishAt={res['publishAt']} | thumb={res['thumbnail']}", flush=True)
            time.sleep(1.5)
        except HttpError as e:
            reason = e.content.decode("utf-8", errors="ignore") if hasattr(e, "content") else str(e)
            print(f"[STOP] {key} HTTP {e.resp.status}: {reason[:300]}", flush=True)
            if "quotaExceeded" in reason or e.resp.status == 403:
                pending.append(key)
                # Mark remaining as pending and stop cleanly
                idx = JOBS.index(job)
                pending.extend(j["key"] for j in JOBS[idx + 1:] if j["key"] not in log["uploads"])
                break
            raise

    print("\n=== RESUMO FINAL ===", flush=True)
    print(f"Enviados com sucesso: {len(log['uploads'])}/{len(JOBS)}", flush=True)
    if pending:
        print(f"Pendentes (cota diária atingida — reset às 05:00 BRT): {pending}", flush=True)


if __name__ == "__main__":
    main()

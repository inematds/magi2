#!/usr/bin/env python3
"""magi2 — motor para gerar vídeo com o MAGI-2 (Sand.ai) a partir de um pedido em YAML.

Subcomandos:
  montar   <pedido.yaml>             imprime o prompt montado nos blocos do MAGI-2
  pedido   <pedido.yaml>             valida, mostra o corpo da chamada e o custo (não chama nada)
  enviar   <pedido.yaml> --sim       chama a API da via escolhida, espera e baixa o MP4
  status   <task_id> [--via kie]     consulta uma tarefa já enviada
  revisar  <video.mp4>               folha de quadros (começo, meio, fim) para conferir rosto e texto
  emendar  <saida.mp4> <a.mp4> ...   emenda clipes curtos (mesmo tamanho e fps) num vídeo só

Nada é enviado sem `enviar --sim`. A chave vem do ambiente (KIE_API_KEY, SAND_API_KEY) e nunca é impressa.
Campos da via kie: segundo o PR l-portet/higgsfree#30 (verified: false). Confira na documentação antes do 1º envio.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

VERSAO = "1.1.0"

MODOS = {"texto": "text-to-video", "imagem": "image-to-video", "referencia": "reference-to-video"}
PROPORCOES = {"21:9", "16:9", "4:3", "1:1", "3:4", "9:16"}
LIMITES_REF = {"imagens": 10, "videos": 5, "audios": 5}
ROTULO_REF = {"imagens": "Image", "videos": "Video", "audios": "Audio"}
DUR_MIN, DUR_MAX = 4, 30
SEG_POR_FALA = 4          # uma fala a cada ~4 s, no máximo (dica de sincronia labial)
FATOR_REFACAO = 2         # orçamento: conte pelo menos uma refação

# US$ por segundo de vídeo, 1080p. kie: 17,6 créditos/s (PR higgsfree#30). sand: sites de terceiros.
PRECO_SEG = {"kie": 0.088, "sand": 0.08}


class ErroPedido(ValueError):
    pass


# ------------------------------------------------------------------ pedido ----
def carregar(caminho: str | Path) -> dict:
    texto = Path(caminho).read_text(encoding="utf-8")
    if str(caminho).endswith(".json"):
        return json.loads(texto)
    import yaml  # PyYAML
    dados = yaml.safe_load(texto)
    if not isinstance(dados, dict):
        raise ErroPedido("o pedido precisa ser um mapa YAML (chave: valor)")
    return dados


def _seg(marca: str) -> float:
    """'0:04' -> 4.0 ; '12.5' -> 12.5"""
    marca = marca.strip()
    if ":" in marca:
        m, s = marca.split(":", 1)
        return int(m) * 60 + float(s)
    return float(marca)


def url_publica(u) -> bool:
    """http(s) e fora de localhost e de rede privada: a API precisa conseguir baixar o arquivo."""
    from urllib.parse import urlparse
    import ipaddress
    try:
        pu = urlparse(str(u))
    except ValueError:
        return False
    if pu.scheme not in ("http", "https") or not pu.hostname:
        return False
    host = pu.hostname.lower()
    if host == "localhost" or host.endswith(".local"):
        return False
    try:
        ip = ipaddress.ip_address(host)
        return not (ip.is_private or ip.is_loopback or ip.is_link_local)
    except ValueError:
        return True


def validar(p: dict) -> list[str]:
    """Levanta ErroPedido no que impede o envio; devolve avisos no que só é arriscado."""
    avisos: list[str] = []
    modo = p.get("modo", "texto")
    if modo not in MODOS:
        raise ErroPedido(f"modo '{modo}' inválido; use {', '.join(MODOS)}")
    dur = p.get("duracao", 10)
    if not isinstance(dur, int) or not DUR_MIN <= dur <= DUR_MAX:
        raise ErroPedido(f"duracao precisa ser inteiro de {DUR_MIN} a {DUR_MAX} s (veio {dur!r})")
    prop = str(p.get("proporcao", "16:9"))
    if modo != "imagem" and prop not in PROPORCOES:
        raise ErroPedido(f"proporcao '{prop}' inválida; use {', '.join(sorted(PROPORCOES))}")

    refs = p.get("referencias") or {}
    quadros = p.get("quadros") or {}
    if modo == "referencia":
        if quadros:
            raise ErroPedido("modo referencia não aceita quadros (primeiro/último); use o modo imagem")
        total = 0
        for tipo, lim in LIMITES_REF.items():
            n = len(refs.get(tipo) or [])
            total += n
            if n > lim:
                raise ErroPedido(f"{tipo}: {n} referências; o limite é {lim}")
            for r in refs.get(tipo) or []:
                if not url_publica(r.get("url", "")):
                    raise ErroPedido(f"{tipo}: toda referência precisa de url pública (http/https, fora de "
                                     f"localhost e de rede privada); veio {r.get('url')!r}")
        if total == 0:
            raise ErroPedido("modo referencia sem nenhuma referência")
    elif refs:
        raise ErroPedido(f"referencias só valem no modo referencia (modo atual: {modo})")
    if modo == "imagem":
        if not url_publica(quadros.get("primeiro", "")):
            raise ErroPedido("modo imagem precisa de quadros.primeiro com url pública")
        if quadros.get("ultimo") and not url_publica(quadros["ultimo"]):
            raise ErroPedido("quadros.ultimo precisa de url pública")
        if "proporcao" in p:
            avisos.append("no modo imagem a proporção segue a imagem; 'proporcao' é ignorada")

    falas = [a for a in p.get("acao") or [] if a.get("fala")]
    if falas:
        if len(falas) > max(1, dur // SEG_POR_FALA):
            avisos.append(f"{len(falas)} falas em {dur} s: mais de uma a cada {SEG_POR_FALA} s, a boca pode escorregar")
        quem = {a["fala"].get("quem") for a in falas if a["fala"].get("quem")}
        vozes = set((p.get("vozes") or {}).keys())
        faltam = sorted(q for q in quem if q not in vozes)
        if faltam:
            avisos.append(f"voz não descrita para: {', '.join(faltam)} (o modelo sorteia a voz)")
    for a in p.get("acao") or []:
        t = str(a.get("t", ""))
        if "-" in t:
            fim = _seg(t.split("-")[-1])
            if fim > dur:
                raise ErroPedido(f"ação '{t}' passa da duração ({dur} s)")
    tam = len(montar(p))
    if tam > 15000:
        raise ErroPedido(f"prompt com {tam} caracteres; o limite do MAGI-2 é 15.000")
    if dur > 10 and p.get("rosto_real"):
        avisos.append("rosto real em mais de 10 s: o rosto tende a mudar; prefira clipes de 5–10 s e `emendar`")
    return avisos


# ------------------------------------------------------------------ prompt ----
def montar(p: dict) -> str:
    modo = p.get("modo", "texto")
    blocos: list[tuple[str, str]] = []
    if p.get("cena"):
        blocos.append(("SCENE CONTEXT", p["cena"].strip()))

    refs = p.get("referencias") or {}
    linhas = []
    for tipo in ("imagens", "videos", "audios"):
        for i, r in enumerate(refs.get(tipo) or [], 1):
            linhas.append(f"{ROTULO_REF[tipo]} {i} - {r.get('funcao', '').strip()}")
    if linhas:
        blocos.append(("ACTIVE REFERENCES", "\n".join(linhas)))

    fmt = []
    if modo != "imagem":
        fmt.append(str(p.get("proporcao", "16:9")))
    if p.get("formato"):
        fmt.append(p["formato"].strip())
    if fmt:
        blocos.append(("FORMAT", ". ".join(fmt)))
    if p.get("prompt_livre"):            # prompt curto, sem blocos (o modelo dirige sozinho)
        blocos.append(("", p["prompt_livre"].strip()))
    if p.get("camera"):
        blocos.append(("CAMERA", p["camera"].strip()))
    if p.get("vozes"):
        blocos.append(("VOICES", "\n".join(f"{k}: {v}" for k, v in p["vozes"].items())))

    acao = []
    for a in p.get("acao") or []:
        linha = f"{a.get('t', '')} {a.get('texto', '')}".strip()
        if a.get("fala"):
            f = a["fala"]
            quem = f"{f['quem']}: " if f.get("quem") else ""
            linha += f' {quem}"{f["diz"]}"'
        acao.append(linha)
    if acao:
        blocos.append(("ACTION TIMING", "\n".join(acao)))
    if p.get("audio_desc"):
        blocos.append(("AUDIO", p["audio_desc"].strip()))

    travas = list(p.get("travas") or [])
    if any(a.get("fala") for a in p.get("acao") or []):
        fim = "Toda fala termina antes do último segundo."
        if fim not in travas:
            travas.append(fim)
    if travas:
        blocos.append(("LOCKS", "\n".join(travas)))
    return "\n\n".join(f"{t}\n{c}" if t else c for t, c in blocos).strip()


def corpo(p: dict) -> dict:
    """Corpo da chamada createTask (via kie)."""
    modo = p.get("modo", "texto")
    inp: dict = {"duration": p.get("duracao", 10), "resolution": "1080p",
                 "generate_audio": bool(p.get("audio", True))}
    prompt = montar(p)
    if prompt:
        inp["prompt"] = prompt
    if modo != "imagem":
        inp["aspect_ratio"] = str(p.get("proporcao", "16:9"))
    if modo == "imagem":
        q = p["quadros"]
        inp["first_frame_url"] = q["primeiro"]
        if q.get("ultimo"):
            inp["last_frame_url"] = q["ultimo"]
    if modo == "referencia":
        refs = p["referencias"]
        for tipo, campo in (("imagens", "reference_image_urls"), ("videos", "reference_video_urls"),
                            ("audios", "reference_audio_urls")):
            if refs.get(tipo):
                inp[campo] = [r["url"] for r in refs[tipo]]
    return {"model": f"magi-2/{MODOS[modo]}", "input": inp}


def custo(p: dict, via: str) -> tuple[float, float]:
    um = round(PRECO_SEG.get(via, PRECO_SEG["kie"]) * p.get("duracao", 10), 2)
    return um, round(um * FATOR_REFACAO, 2)


# --------------------------------------------------------------------- vias ---
def _http(url: str, chave: str, dados: dict | None = None) -> dict:
    req = urllib.request.Request(url, data=json.dumps(dados).encode() if dados is not None else None,
                                 headers={"Authorization": f"Bearer {chave}", "Content-Type": "application/json"},
                                 method="POST" if dados is not None else "GET")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def _chave(nome: str) -> str:
    v = os.environ.get(nome, "").strip()
    if not v:
        raise SystemExit(f"falta {nome} no ambiente (export {nome}=...); a chave nunca é impressa")
    return v


class ViaKie:
    base = "https://api.kie.ai/api/v1/jobs"

    def enviar(self, body: dict) -> str:
        j = _http(f"{self.base}/createTask", _chave("KIE_API_KEY"), body)
        tid = (j.get("data") or {}).get("taskId")
        if not tid:
            raise SystemExit(f"kie não devolveu taskId: {str(j)[:300]}")
        return tid

    def status(self, tid: str) -> tuple[str, str | None, dict]:
        j = _http(f"{self.base}/recordInfo?taskId={tid}", _chave("KIE_API_KEY"))
        d = j.get("data") or {}
        estado = str(d.get("state") or d.get("status") or "?").lower()
        url = None
        rj = d.get("resultJson")
        if isinstance(rj, str):
            try:
                rj = json.loads(rj)
            except ValueError:
                rj = {}
        if isinstance(rj, dict):
            urls = rj.get("resultUrls") or rj.get("result_urls") or []
            url = urls[0] if urls else None
        return estado, url, d


class ViaSand:
    """API oficial (platform.sand.ai). Endpoint e campos ainda não confirmados: preencher antes de usar."""

    def enviar(self, body: dict) -> str:
        raise SystemExit("via sand ainda não configurada: confira a documentação em https://platform.sand.ai/ "
                         "e preencha ViaSand em magi2.py (veja PLAYBOOK.md, passo 9)")

    status = enviar


VIAS = {"kie": ViaKie, "sand": ViaSand}


def esperar(via, tid: str, limite: int = 1800, intervalo: int = 15) -> str:
    t0 = time.time()
    while time.time() - t0 < limite:
        estado, url, d = via.status(tid)
        print(f"  {int(time.time() - t0):4d}s  {estado}", flush=True)
        if url and estado in {"success", "succeeded", "completed", "done"}:
            return url
        if estado in {"fail", "failed", "error"}:
            raise SystemExit(f"tarefa {tid} falhou: {d.get('failMsg') or d.get('failCode') or str(d)[:300]}")
        time.sleep(intervalo)
    raise SystemExit(f"tarefa {tid} passou de {limite}s; consulte depois com: magi2.py status {tid}")


def baixar(url: str, destino: Path) -> Path:
    destino.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=300) as r, open(destino, "wb") as f:
        shutil.copyfileobj(r, f)
    return destino


# ------------------------------------------------------------------- ffmpeg ---
def _ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise SystemExit("ffmpeg não encontrado no PATH")
    return exe


def duracao_video(video: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def revisar(video: Path, saida: Path | None = None, n: int = 6) -> Path:
    """Folha com n quadros espalhados do começo ao fim (para ver se o rosto e o texto se mantêm)."""
    saida = saida or video.with_suffix(".revisao.png")
    d = duracao_video(video)
    pasta = saida.parent / (saida.stem + "_q")
    pasta.mkdir(parents=True, exist_ok=True)
    quadros = []
    com_texto = "drawtext" in subprocess.run([_ffmpeg(), "-hide_banner", "-filters"], capture_output=True,
                                             text=True).stdout
    for i in range(n):
        t = d * (i + 0.5) / n
        q = pasta / f"q{i}.png"
        subprocess.run([_ffmpeg(), "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=480:270:force_original_aspect_ratio=decrease,pad=480:270:(ow-iw)/2:(oh-ih)/2"
                        + (f",drawtext=text='{t:.1f}s':x=8:y=8:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.6"
                           if com_texto else ""),
                        str(q)], check=True)
        quadros.append(q)
    entradas = sum((["-i", str(q)] for q in quadros), [])
    cols = 3
    linhas = -(-n // cols)
    layout = "|".join(_pos(i, cols) for i in range(n))
    subprocess.run([_ffmpeg(), "-y", "-v", "error", *entradas, "-filter_complex",
                    f"xstack=inputs={n}:layout={layout}:fill=black", str(saida)], check=True)
    shutil.rmtree(pasta, ignore_errors=True)
    print(f"folha de revisão: {saida} ({n} quadros, {linhas} linhas)")
    return saida


def _pos(i: int, cols: int) -> str:
    c, l = i % cols, i // cols
    x = "+".join(["w0"] * c) if c else "0"
    y = "+".join(["h0"] * l) if l else "0"
    return f"{x}_{y}"


def _tem_audio(video: Path) -> bool:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout
    return bool(out.strip())


def _tamanho(video: Path) -> tuple[int, int]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=s=x:p=0", str(video)], capture_output=True, text=True, check=True).stdout
    w, h = out.strip().split("x")[:2]
    return int(w), int(h)


def emendar(saida: Path, clipes: list[Path]) -> Path:
    """Emenda clipes reencodando no tamanho do 1º clipe, a 25 fps.

    Clipe de outro tamanho ganha escala com faixas pretas; clipe sem áudio (gerado com audio: false) ganha silêncio."""
    if len(clipes) < 2:
        raise SystemExit("emendar precisa de pelo menos 2 clipes")
    for c in clipes:
        if not Path(c).exists():
            raise SystemExit(f"clipe não encontrado: {c}")
    w, h = _tamanho(clipes[0])
    entradas: list[str] = []
    filtros: list[str] = []
    pares = ""
    idx = 0
    for i, c in enumerate(clipes):
        entradas += ["-i", str(c)]
        vi, idx = idx, idx + 1
        filtros.append(f"[{vi}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
                       f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=25,format=yuv420p[v{i}]")
        if _tem_audio(c):
            filtros.append(f"[{vi}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}]")
        else:
            entradas += ["-f", "lavfi", "-t", f"{duracao_video(c):.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
            ai, idx = idx, idx + 1
            filtros.append(f"[{ai}:a]aformat=channel_layouts=stereo[a{i}]")
        pares += f"[v{i}][a{i}]"
    n = len(clipes)
    filtro = ";".join(filtros) + f";{pares}concat=n={n}:v=1:a=1[v][a]"
    r = subprocess.run([_ffmpeg(), "-y", "-v", "error", *entradas, "-filter_complex", filtro, "-map", "[v]",
                        "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
                        "-b:a", "192k", str(saida)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg não conseguiu emendar: {r.stderr.strip()[-400:]}")
    print(f"emendado: {saida} ({n} clipes, {w}x{h})")
    return saida


# ---------------------------------------------------------------------- cli ---
def _mostrar_pedido(p: dict, via: str) -> dict:
    avisos = validar(p)
    body = corpo(p)
    um, com_refacao = custo(p, via)
    print(json.dumps(body, ensure_ascii=False, indent=2))
    print(f"\nvia: {via} · {p.get('duracao', 10)} s · custo ~US$ {um:.2f} por tentativa "
          f"(orçamento com refação: ~US$ {com_refacao:.2f})")
    for a in avisos:
        print(f"aviso: {a}")
    return body


def _via(arg: str | None, p: dict) -> str:
    v = arg or p.get("via", "kie")
    if v not in VIAS:
        raise ErroPedido(f"via '{v}' não existe; use {', '.join(sorted(VIAS))}")
    return v


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="magi2", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--versao", action="version", version=f"magi2 {VERSAO}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("montar"); s.add_argument("pedido")
    s = sub.add_parser("pedido"); s.add_argument("pedido"); s.add_argument("--via", choices=sorted(VIAS))
    s = sub.add_parser("enviar"); s.add_argument("pedido"); s.add_argument("--via", choices=sorted(VIAS))
    s.add_argument("--sim", action="store_true", help="confirma o gasto; sem isto nada é enviado")
    s.add_argument("--saida", default=None, help="MP4 de saída (padrão: ao lado do pedido)")
    s = sub.add_parser("status"); s.add_argument("task_id"); s.add_argument("--via", default="kie", choices=sorted(VIAS))
    s = sub.add_parser("revisar"); s.add_argument("video"); s.add_argument("--quadros", type=int, default=6)
    s = sub.add_parser("emendar"); s.add_argument("saida"); s.add_argument("clipes", nargs="+")
    a = ap.parse_args(argv)

    try:
        if a.cmd == "montar":
            p = carregar(a.pedido)
            for av in validar(p):
                print(f"aviso: {av}", file=sys.stderr)
            print(montar(p))
        elif a.cmd == "pedido":
            p = carregar(a.pedido)
            _mostrar_pedido(p, _via(a.via, p))
        elif a.cmd == "enviar":
            p = carregar(a.pedido)
            via_nome = _via(a.via, p)
            body = _mostrar_pedido(p, via_nome)
            if not a.sim:
                print("\nnada enviado: repita com --sim para confirmar o gasto")
                return 0
            via = VIAS[via_nome]()
            tid = via.enviar(body)
            print(f"enviado: task {tid}")
            log = Path(a.pedido).with_suffix(".tarefas.txt")
            with open(log, "a", encoding="utf-8") as f:
                f.write(f"{time.strftime('%Y-%m-%d %H:%M')} {via_nome} {tid}\n")
            url = esperar(via, tid)
            destino = Path(a.saida) if a.saida else Path(a.pedido).with_suffix(".mp4")
            baixar(url, destino)
            print(f"baixado: {destino}")
            revisar(destino)
        elif a.cmd == "status":
            estado, url, _ = VIAS[a.via]().status(a.task_id)
            print(f"estado: {estado}")
            if url:
                print(f"vídeo: {url}\nbaixe com: curl -L -o video.mp4 '{url}' && python3 magi2.py revisar video.mp4")
        elif a.cmd == "revisar":
            revisar(Path(a.video), n=a.quadros)
        elif a.cmd == "emendar":
            emendar(Path(a.saida), [Path(c) for c in a.clipes])
    except ErroPedido as e:
        print(f"erro no pedido: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

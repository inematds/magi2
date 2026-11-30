"""Testes do motor magi2 — rodam sem rede e sem chave: python3 -m unittest discover -s tests"""
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import magi2  # noqa: E402

MODELOS = sorted((RAIZ / "modelos").glob("*.yaml"))


class TestModelos(unittest.TestCase):
    def test_tem_os_dez_modelos(self):
        self.assertGreaterEqual(len(MODELOS), 10)

    def test_todo_modelo_valida_e_monta(self):
        for m in MODELOS:
            with self.subTest(m.name):
                p = magi2.carregar(m)
                magi2.validar(p)
                texto = magi2.montar(p)
                self.assertTrue(texto)
                b = magi2.corpo(p)
                self.assertTrue(b["model"].startswith("magi-2/"))
                self.assertEqual(b["input"]["resolution"], "1080p")


class TestMontar(unittest.TestCase):
    def base(self, **extra):
        p = {"modo": "texto", "duracao": 10, "proporcao": "16:9", "cena": "Uma cena.",
             "vozes": {"Ana": "calma"},
             "acao": [{"t": "0:00-0:04", "texto": "Ela sorri.", "fala": {"quem": "Ana", "diz": "Oi."}}],
             "audio_desc": "Sem música.", "travas": ["Sem texto."]}
        p.update(extra)
        return p

    def test_ordem_dos_blocos(self):
        t = magi2.montar(self.base())
        ordem = [t.index(b) for b in ("SCENE CONTEXT", "FORMAT", "VOICES", "ACTION TIMING", "AUDIO", "LOCKS")]
        self.assertEqual(ordem, sorted(ordem))

    def test_fala_entre_aspas_com_nome(self):
        self.assertIn('Ana: "Oi."', magi2.montar(self.base()))

    def test_trava_de_fim_da_fala_entra_sozinha(self):
        self.assertIn("Toda fala termina antes do último segundo.", magi2.montar(self.base()))

    def test_prompt_livre_antes_das_travas(self):
        t = magi2.montar({"modo": "texto", "duracao": 8, "prompt_livre": "Três momentos.", "travas": ["Sem texto."]})
        self.assertLess(t.index("Três momentos."), t.index("LOCKS"))

    def test_sem_fala_sem_trava_de_fim(self):
        p = self.base(acao=[{"t": "0:00-0:04", "texto": "Ela anda."}])
        self.assertNotIn("Toda fala termina", magi2.montar(p))

    def test_referencias_numeradas_na_ordem(self):
        p = {"modo": "referencia", "duracao": 8, "proporcao": "9:16",
             "referencias": {"imagens": [{"url": "https://a/1.png", "funcao": "rosto"},
                                         {"url": "https://a/2.png", "funcao": "sala"}],
                             "audios": [{"url": "https://a/v.mp3", "funcao": "voz"}]}}
        t = magi2.montar(p)
        self.assertLess(t.index("Image 1 - rosto"), t.index("Image 2 - sala"))
        self.assertIn("Audio 1 - voz", t)
        b = magi2.corpo(p)["input"]
        self.assertEqual(b["reference_image_urls"], ["https://a/1.png", "https://a/2.png"])
        self.assertEqual(b["reference_audio_urls"], ["https://a/v.mp3"])


class TestValidar(unittest.TestCase):
    def test_duracao_fora_do_limite(self):
        for d in (3, 31, 10.5):
            with self.subTest(d), self.assertRaises(magi2.ErroPedido):
                magi2.validar({"modo": "texto", "duracao": d})

    def test_proporcao_invalida(self):
        with self.assertRaises(magi2.ErroPedido):
            magi2.validar({"modo": "texto", "duracao": 8, "proporcao": "2:1"})

    def test_limite_de_imagens(self):
        imgs = [{"url": f"https://a/{i}.png"} for i in range(11)]
        with self.assertRaises(magi2.ErroPedido):
            magi2.validar({"modo": "referencia", "duracao": 8, "referencias": {"imagens": imgs}})

    def test_referencia_sem_url_publica(self):
        with self.assertRaises(magi2.ErroPedido):
            magi2.validar({"modo": "referencia", "duracao": 8, "referencias": {"imagens": [{"url": "foto.png"}]}})

    def test_referencia_nao_mistura_com_quadros(self):
        with self.assertRaises(magi2.ErroPedido):
            magi2.validar({"modo": "referencia", "duracao": 8, "quadros": {"primeiro": "https://a/q.png"},
                           "referencias": {"imagens": [{"url": "https://a/1.png"}]}})

    def test_url_local_ou_privada_barrada(self):
        for u in ("http://localhost/a.png", "http://127.0.0.1/a.png", "http://192.168.0.5/a.png",
                  "http://10.0.0.2/a.png", "ftp://a.com/a.png", "foto.png"):
            with self.subTest(u), self.assertRaises(magi2.ErroPedido):
                magi2.validar({"modo": "referencia", "duracao": 8, "referencias": {"imagens": [{"url": u}]}})
        self.assertTrue(magi2.url_publica("https://exemplo.com/a.png"))

    def test_prompt_longo_demais(self):
        with self.assertRaises(magi2.ErroPedido):
            magi2.validar({"modo": "texto", "duracao": 8, "cena": "x" * 15001})

    def test_via_invalida(self):
        with self.assertRaises(magi2.ErroPedido):
            magi2._via(None, {"via": "xyz"})
        with self.assertRaises(SystemExit):
            magi2.main(["pedido", str(RAIZ / "modelos" / "01-motion-graphics.yaml"), "--via", "xyz"])

    def test_imagem_sem_primeiro_quadro(self):
        with self.assertRaises(magi2.ErroPedido):
            magi2.validar({"modo": "imagem", "duracao": 8})

    def test_acao_passa_da_duracao(self):
        with self.assertRaises(magi2.ErroPedido):
            magi2.validar({"modo": "texto", "duracao": 8, "acao": [{"t": "0:06-0:10", "texto": "x"}]})

    def test_aviso_falas_demais(self):
        acao = [{"t": f"0:0{i}-0:0{i+1}", "texto": "", "fala": {"quem": "A", "diz": "oi"}} for i in range(5)]
        avisos = magi2.validar({"modo": "texto", "duracao": 8, "vozes": {"A": "x"}, "acao": acao})
        self.assertTrue(any("mais de uma a cada" in a for a in avisos))

    def test_aviso_voz_nao_descrita(self):
        avisos = magi2.validar({"modo": "texto", "duracao": 8,
                                "acao": [{"t": "0:00-0:04", "fala": {"quem": "Zé", "diz": "oi"}}]})
        self.assertTrue(any("Zé" in a for a in avisos))

    def test_aviso_rosto_real_longo(self):
        avisos = magi2.validar({"modo": "texto", "duracao": 20, "rosto_real": True})
        self.assertTrue(any("rosto real" in a for a in avisos))


class TestCustoEEnvio(unittest.TestCase):
    def test_custo_kie(self):
        um, dobro = magi2.custo({"duracao": 30}, "kie")
        self.assertAlmostEqual(um, 2.64)
        self.assertAlmostEqual(dobro, 5.28)
        self.assertEqual(magi2.custo({"duracao": 8}, "kie"), (0.7, 1.4))

    def test_ultimo_quadro_precisa_url_publica(self):
        with self.assertRaises(magi2.ErroPedido):
            magi2.validar({"modo": "imagem", "duracao": 8,
                           "quadros": {"primeiro": "https://a.com/q.png", "ultimo": "http://localhost/y.jpg"}})

    def test_enviar_sem_sim_nao_toca_rede(self):
        modelo = str(RAIZ / "modelos" / "01-motion-graphics.yaml")
        with mock.patch.object(magi2, "_http", side_effect=AssertionError("chamou a rede")):
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(magi2.main(["enviar", modelo]), 0)
        self.assertIn("nada enviado", buf.getvalue())

    def test_enviar_kie_monta_chamada_e_baixa(self):
        modelo = RAIZ / "modelos" / "01-motion-graphics.yaml"
        chamadas = []

        def falso(url, chave, dados=None):
            chamadas.append((url, dados))
            if dados is not None:
                return {"code": 200, "data": {"taskId": "t123"}}
            return {"data": {"state": "success", "resultJson": json.dumps({"resultUrls": ["https://r/v.mp4"]})}}

        with tempfile.TemporaryDirectory() as d:
            ped = Path(d) / "p.yaml"
            shutil.copy(modelo, ped)
            with mock.patch.object(magi2, "_http", side_effect=falso), \
                    mock.patch.object(magi2, "baixar") as bx, mock.patch.object(magi2, "revisar"), \
                    mock.patch.dict("os.environ", {"KIE_API_KEY": "x"}), redirect_stdout(io.StringIO()):
                self.assertEqual(magi2.main(["enviar", str(ped), "--sim"]), 0)
            self.assertTrue(chamadas[0][0].endswith("/createTask"))
            self.assertEqual(chamadas[0][1]["model"], "magi-2/text-to-video")
            self.assertIn("taskId=t123", chamadas[1][0])
            bx.assert_called_once()
            self.assertIn("t123", (Path(d) / "p.tarefas.txt").read_text())

    def test_via_sand_ainda_nao_configurada(self):
        with self.assertRaises(SystemExit):
            magi2.ViaSand().enviar({})

    def test_sem_chave_para(self):
        with mock.patch.dict("os.environ", {}, clear=True), self.assertRaises(SystemExit):
            magi2._chave("KIE_API_KEY")


@unittest.skipUnless(shutil.which("ffmpeg"), "precisa de ffmpeg")
class TestFfmpeg(unittest.TestCase):
    def clipe(self, d, nome, cor, tam="320x180", som=True):
        saida = Path(d) / nome
        audio = ["-f", "lavfi", "-i", "sine=frequency=440:duration=2", "-shortest", "-c:a", "aac"] if som else ["-an"]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color={cor}:s={tam}:d=2:r=25",
                        *audio, "-c:v", "libx264", "-pix_fmt", "yuv420p", str(saida)], check=True)
        return saida

    def test_emendar_clipe_mudo_e_tamanho_diferente(self):
        with tempfile.TemporaryDirectory() as d:
            a = self.clipe(d, "a.mp4", "red")
            b = self.clipe(d, "b.mp4", "blue", tam="180x320", som=False)
            junto = Path(d) / "junto.mp4"
            with redirect_stdout(io.StringIO()):
                magi2.emendar(junto, [a, b])
            self.assertEqual(magi2._tamanho(junto), (320, 180))
            self.assertTrue(magi2._tem_audio(junto))
            self.assertAlmostEqual(magi2.duracao_video(junto), 4.0, delta=0.3)

    def test_emendar_clipe_inexistente(self):
        with tempfile.TemporaryDirectory() as d:
            a = self.clipe(d, "a.mp4", "red")
            with self.assertRaises(SystemExit):
                magi2.emendar(Path(d) / "x.mp4", [a, Path(d) / "nao-existe.mp4"])

    def test_revisar_e_emendar(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = self.clipe(d, "a.mp4", "red"), self.clipe(d, "b.mp4", "blue")
            junto = Path(d) / "junto.mp4"
            with redirect_stdout(io.StringIO()):
                magi2.emendar(junto, [a, b])
                self.assertAlmostEqual(magi2.duracao_video(junto), 4.0, delta=0.3)
                folha = magi2.revisar(junto)
            self.assertTrue(folha.exists() and folha.stat().st_size > 0)


if __name__ == "__main__":
    unittest.main()

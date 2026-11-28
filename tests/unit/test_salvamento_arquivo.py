import importlib.util
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


def carregarModuloSalvamento():
	"""Carrega o módulo de salvamento com dependências NVDA e wxPython simuladas."""
	wx = types.ModuleType("wx")
	ui = types.ModuleType("ui")
	logHandler = types.ModuleType("logHandler")
	wx.ID_OK = 1
	wx.ID_CANCEL = 0
	wx.FD_SAVE = 2
	wx.FD_OVERWRITE_PROMPT = 4
	wx.FileDialog = None
	ui.message = lambda _mensagem: None
	logHandler.log = types.SimpleNamespace(error=Mock())

	modulosOriginais = {nome: sys.modules.get(nome) for nome in ("wx", "ui", "logHandler")}
	sys.modules.update({"wx": wx, "ui": ui, "logHandler": logHandler})
	try:
		caminho = (
			Path(__file__).resolve().parents[2]
			/ "addon"
			/ "globalPlugins"
			/ "ClipBoardEditor"
			/ "salvamento_arquivo.py"
		)
		especificacao = importlib.util.spec_from_file_location("modulo_salvamento_teste", caminho)
		modulo = importlib.util.module_from_spec(especificacao)
		especificacao.loader.exec_module(modulo)
		return modulo, wx, ui, logHandler
	finally:
		for nome, original in modulosOriginais.items():
			if original is None:
				sys.modules.pop(nome, None)
			else:
				sys.modules[nome] = original


class DialogoArquivoSimulado:
	def __init__(self, resposta, caminho, indiceFiltro=0):
		self.resposta = resposta
		self.caminho = caminho
		self.indiceFiltro = indiceFiltro
		self.destruido = False

	def SetFilterIndex(self, indice):
		self.indiceFiltro = indice

	def ShowModal(self):
		return self.resposta

	def GetPath(self):
		return self.caminho

	def GetFilterIndex(self):
		return self.indiceFiltro

	def Destroy(self):
		self.destruido = True


class TesteSalvamentoArquivo(unittest.TestCase):
	def setUp(self):
		self.modulo, self.wx, self.ui, self.logHandler = carregarModuloSalvamento()
		self.modulo.__dict__["_"] = lambda texto: texto
		self.mensagens = []
		self.ui.message = self.mensagens.append

	def test_salva_texto_com_extensao_sugerida_e_preserva_conteudo(self):
		with tempfile.TemporaryDirectory() as diretorio:
			caminho = str(Path(diretorio) / "saida")
			dialogo = DialogoArquivoSimulado(self.wx.ID_OK, caminho)
			opcoesDialogo = {}

			def criarDialogo(*args, **kwargs):
				opcoesDialogo.update(kwargs)
				return dialogo

			self.wx.FileDialog = criarDialogo

			resultado = self.modulo.salvarComoArquivo(None, "linha 1\nlinha 2", "json")

			caminhoSalvo = Path(f"{caminho}.json")
			self.assertTrue(resultado)
			self.assertEqual(caminhoSalvo.read_text(encoding="utf-8"), "linha 1\nlinha 2")
			self.assertTrue(dialogo.destruido)
			self.assertEqual(opcoesDialogo["defaultFile"], "clipboard.json")
			self.assertIn("Texto (*.txt)|*.txt", opcoesDialogo["wildcard"])
			self.assertEqual(opcoesDialogo["style"], self.wx.FD_SAVE | self.wx.FD_OVERWRITE_PROMPT)
			self.assertEqual(dialogo.indiceFiltro, 1)
			self.assertIn(str(caminhoSalvo), self.mensagens[-1])

	def test_cancelamento_nao_cria_arquivo_e_anuncia(self):
		with tempfile.TemporaryDirectory() as diretorio:
			caminho = str(Path(diretorio) / "cancelado.txt")
			dialogo = DialogoArquivoSimulado(self.wx.ID_CANCEL, caminho)
			self.wx.FileDialog = lambda *args, **kwargs: dialogo

			resultado = self.modulo.salvarComoArquivo(None, "texto")

			self.assertIsNone(resultado)
			self.assertFalse(Path(caminho).exists())
			self.assertTrue(dialogo.destruido)
			self.assertIn("cancelado", self.mensagens[-1].lower())

	def test_erro_de_escrita_e_registrado_e_anunciado(self):
		dialogo = DialogoArquivoSimulado(self.wx.ID_OK, "caminho-invalido.txt")
		self.wx.FileDialog = lambda *args, **kwargs: dialogo

		with patch("builtins.open", side_effect=PermissionError("acesso negado")):
			resultado = self.modulo.salvarComoArquivo(None, "texto")

		self.assertFalse(resultado)
		self.logHandler.log.error.assert_called_once()
		self.assertIn("acesso negado", self.mensagens[-1])

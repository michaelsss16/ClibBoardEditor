import importlib.util
import sys
import types
import unittest
from pathlib import Path


def carregarModuloPlugin():
	"""Carrega o módulo sem exigir uma instalação real do NVDA ou wxPython."""
	modulosOriginais = {}
	modulosFakes = {
		"globalPluginHandler": types.ModuleType("globalPluginHandler"),
		"scriptHandler": types.ModuleType("scriptHandler"),
		"wx": types.ModuleType("wx"),
		"api": types.ModuleType("api"),
		"gui": types.ModuleType("gui"),
		"ui": types.ModuleType("ui"),
		"logHandler": types.ModuleType("logHandler"),
	}

	for nome, modulo in modulosFakes.items():
		modulosOriginais[nome] = sys.modules.get(nome)
		sys.modules[nome] = modulo

	try:
		modulosFakes["globalPluginHandler"].GlobalPlugin = type("GlobalPlugin", (), {})

		def script(**_opcoes):
			return lambda funcao: funcao

		modulosFakes["scriptHandler"].script = script
		modulosFakes["wx"].Dialog = type("Dialog", (), {})
		modulosFakes["logHandler"].log = type("Log", (), {"error": lambda *args, **kwargs: None})()

		caminho = (
			Path(__file__).resolve().parents[2]
			/ "addon"
			/ "globalPlugins"
			/ "ClipBoardEditor"
			/ "__init__.py"
		)
		especificacao = importlib.util.spec_from_file_location("plugin_clipboard_editor", caminho)
		modulo = importlib.util.module_from_spec(especificacao)
		especificacao.loader.exec_module(modulo)
		return modulo
	finally:
		for nome, original in modulosOriginais.items():
			if original is None:
				sys.modules.pop(nome, None)
			else:
				sys.modules[nome] = original


class TestPadronizacaoInit(unittest.TestCase):
	def setUp(self):
		self.modulo = carregarModuloPlugin()

	def test_detecta_formatos_sem_alterar_textos(self):
		self.assertEqual(self.modulo.detectarFormato('{"a": 1}'), "json")
		self.assertEqual(self.modulo.detectarFormato("<root><item /></root>"), "xml")
		self.assertEqual(self.modulo.detectarFormato("SELECT * FROM tabela"), "sql")
		self.assertIsNone(self.modulo.detectarFormato("texto simples"))

	def test_respeita_limite_de_analise(self):
		textoGrande = "x" * (self.modulo.LIMITE_ANALISE_MAXIMA + 1)
		self.assertIsNone(self.modulo.detectarFormato(textoGrande))
		self.assertEqual(self.modulo.formatarSQL(textoGrande), textoGrande)

	def test_preserva_literais_sql(self):
		resultado = self.modulo.formatarSQL("SELECT 'a' WHERE nome = 'José'")
		self.assertIn("'a'", resultado)
		self.assertIn("'José'", resultado)

	def test_formatar_xml_produto_xml_valido(self):
		resultado = self.modulo.formatarXML("<root><item>texto</item></root>")
		self.assertIn("<root>", resultado)
		self.assertIn("<item>texto</item>", resultado)

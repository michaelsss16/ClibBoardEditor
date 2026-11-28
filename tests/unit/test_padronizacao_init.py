import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import Mock


def carregarModuloPlugin():
	"""Carrega o módulo sem exigir uma instalação real do NVDA ou wxPython."""
	modulosOriginais = {}
	modulosFakes = {
		"globalPluginHandler": types.ModuleType("globalPluginHandler"),
		"addonHandler": types.ModuleType("addonHandler"),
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
		modulosFakes["addonHandler"].initTranslation = lambda: None

		def script(**_opcoes):
			return lambda funcao: funcao

		modulosFakes["scriptHandler"].script = script
		modulosFakes["wx"].Dialog = type("Dialog", (), {})
		modulosFakes["wx"].MOD_CONTROL = 1
		modulosFakes["wx"].MOD_SHIFT = 2
		modulosFakes["wx"].WXK_RETURN = 13
		modulosFakes["wx"].WXK_NUMPAD_ENTER = 14
		modulosFakes["wx"].WXK_ESCAPE = 27
		modulosFakes["logHandler"].log = type("Log", (), {"error": lambda *args, **kwargs: None})()

		caminho = (
			Path(__file__).resolve().parents[2]
			/ "addon"
			/ "globalPlugins"
			/ "ClipBoardEditor"
			/ "__init__.py"
		)
		especificacao = importlib.util.spec_from_file_location(
			"plugin_clipboard_editor",
			caminho,
			submodule_search_locations=[str(caminho.parent)],
		)
		modulo = importlib.util.module_from_spec(especificacao)
		sys.modules[especificacao.name] = modulo
		try:
			especificacao.loader.exec_module(modulo)
		finally:
			sys.modules.pop(f"{especificacao.name}.salvamento_arquivo", None)
			sys.modules.pop(especificacao.name, None)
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

	def test_atalhos_salvar_e_salvar_como_disparam_fluxos_distintos(self):
		dialogo = self.modulo.DialogoEditorAreaTransferencia.__new__(
			self.modulo.DialogoEditorAreaTransferencia,
		)
		dialogo.listaHistorico = types.SimpleNamespace(HasFocus=lambda: False)
		dialogo.salvarEFechar = Mock()
		dialogo.salvarComoArquivo = Mock()

		class Evento:
			def __init__(self, modificadores):
				self.modificadores = modificadores
				self.propagacaoInterrompida = False

			def GetKeyCode(self):
				return ord("S")

			def GetModifiers(self):
				return self.modificadores

			def StopPropagation(self):
				self.propagacaoInterrompida = True

			def Skip(self):
				raise AssertionError("O atalho não deve ser propagado.")

		eventoSalvar = Evento(self.modulo.wx.MOD_CONTROL)
		dialogo.aoPressionarTecla(eventoSalvar)
		dialogo.salvarEFechar.assert_called_once()
		dialogo.salvarComoArquivo.assert_not_called()
		self.assertTrue(eventoSalvar.propagacaoInterrompida)

		dialogo.salvarEFechar.reset_mock()
		eventoSalvarComo = Evento(self.modulo.wx.MOD_CONTROL | self.modulo.wx.MOD_SHIFT)
		dialogo.aoPressionarTecla(eventoSalvarComo)
		dialogo.salvarComoArquivo.assert_called_once()
		dialogo.salvarEFechar.assert_not_called()
		self.assertTrue(eventoSalvarComo.propagacaoInterrompida)

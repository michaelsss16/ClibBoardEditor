import globalPluginHandler
import addonHandler
from scriptHandler import script

import wx
import api
import gui
import ui
import logHandler

import json
import re
import xml.etree.ElementTree as ET

from . import salvamento_arquivo

addonHandler.initTranslation()

# ============================================================
# CONFIGURAÇÕES E CONSTANTES
# ============================================================

LIMITE_ANALISE_MAXIMA = 300_000

EXPRESSAO_ESPACOS_EM_BRANCO = re.compile(r"\s+")
EXPRESSAO_LITERAIS_SQL = re.compile(r"'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"")
EXPRESSAO_DETECCAO_SQL = re.compile(
	r"^(SELECT|INSERT|UPDATE|DELETE|WITH|CREATE|ALTER|"
	r"DROP|TRUNCATE|EXEC|EXECUTE|MERGE|DECLARE|SET)\b",
	re.IGNORECASE,
)
EXPRESSAO_INICIO_XML = re.compile(r"^<[\w:.-]+(?:\s|>)", re.DOTALL)

# ============================================================
# IDENTIFICAÇÃO DE FORMATOS
# ============================================================


def detectarFormato(texto):
	"""Identifica JSON, XML ou SQL sem alterar o texto recebido."""
	if not texto or len(texto) > LIMITE_ANALISE_MAXIMA:
		return None

	conteudo = texto.strip()
	if not conteudo:
		return None

	# JSON: objetos e arrays.
	if (conteudo.startswith("{") and conteudo.endswith("}")) or (
		conteudo.startswith("[") and conteudo.endswith("]")
	):
		try:
			json.loads(conteudo)
			return "json"
		except json.JSONDecodeError:
			pass

	# XML.
	if conteudo.startswith("<?xml") or EXPRESSAO_INICIO_XML.match(conteudo):
		try:
			ET.fromstring(conteudo)
			return "xml"
		except Exception:
			pass

	# SQL.
	if EXPRESSAO_DETECCAO_SQL.match(conteudo):
		return "sql"

	return None


# ============================================================
# FORMATADOR SQL
# ============================================================


def formatarSQL(texto):
	"""Protege literais de texto antes de aplicar quebras às palavras-chave SQL."""
	if len(texto) > LIMITE_ANALISE_MAXIMA:
		return texto

	literais = []

	def salvarLiteral(resultadoCorrespondente):
		literais.append(resultadoCorrespondente.group(0))
		return f"__SQL_LITERAL_{len(literais) - 1}__"

	textoProtegido = EXPRESSAO_LITERAIS_SQL.sub(salvarLiteral, texto)
	textoFormatado = EXPRESSAO_ESPACOS_EM_BRANCO.sub(" ", textoProtegido.strip())

	palavrasChave = [
		"SELECT",
		"FROM",
		"WHERE",
		"INNER JOIN",
		"LEFT JOIN",
		"RIGHT JOIN",
		"FULL JOIN",
		"JOIN",
		"ON",
		"AND",
		"OR",
		"GROUP BY",
		"ORDER BY",
		"HAVING",
		"UNION ALL",
		"UNION",
		"INSERT INTO",
		"VALUES",
		"UPDATE",
		"SET",
		"DELETE FROM",
		"CREATE TABLE",
		"ALTER TABLE",
		"DROP TABLE",
		"WHEN",
		"THEN",
		"ELSE",
		"END",
		"LIMIT",
		"OFFSET",
	]

	for palavraChave in sorted(palavrasChave, key=len, reverse=True):
		padrao = r"\b" + re.escape(palavraChave) + r"\b"
		textoFormatado = re.sub(
			padrao,
			"\n" + palavraChave,
			textoFormatado,
			flags=re.IGNORECASE,
		)

	linhas = textoFormatado.splitlines()
	resultado = []

	for linha in linhas:
		linha = linha.strip()
		if not linha:
			continue

		linhaMaiuscula = linha.upper()
		if linhaMaiuscula.startswith(("AND ", "OR ", "ON ")):
			resultado.append("    " + linha)
		else:
			resultado.append(linha)

	sqlFinal = "\n".join(resultado).strip()

	# Restaura as strings literais originais
	for indice, literal in enumerate(literais):
		sqlFinal = sqlFinal.replace(f"__SQL_LITERAL_{indice}__", literal)

	return sqlFinal


# ============================================================
# FORMATADOR XML
# ============================================================


def formatarXML(texto):
	"""Organiza um documento XML válido preservando seu conteúdo."""
	raiz = ET.fromstring(texto)
	if hasattr(ET, "indent"):
		ET.indent(raiz, space="    ")
		return ET.tostring(raiz, encoding="unicode")
	else:
		from xml.dom import minidom

		documentoAnalisado = minidom.parseString(texto)
		textoFormatado = documentoAnalisado.toprettyxml(indent="    ")
		return "\n".join(linha for linha in textoFormatado.splitlines() if linha.strip())


# ============================================================
# DIÁLOGO DO EDITOR
# ============================================================


class DialogoEditorAreaTransferencia(wx.Dialog):
	def __init__(self, pai, textoAreaTransferencia, historico):
		super().__init__(
			pai,
			title="Editor da área de transferência",
			size=(1000, 550),
			style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
		)

		self.historico = list(historico)
		self.formatoDetectado = None
		self._temporizadorFormato = None

		# ----------------------------------------------------
		# ÁREA PRINCIPAL
		# ----------------------------------------------------

		organizadorPrincipal = wx.BoxSizer(wx.VERTICAL)

		instrucaoEdicao = wx.StaticText(
			self,
			label=_(
				"Edite o conteúdo. Pressione Ctrl+S para salvar e fechar, "
				"Ctrl+Shift+S para salvar como, ou ESC para cancelar.",
			),
		)

		organizadorPrincipal.Add(
			instrucaoEdicao,
			0,
			wx.ALL,
			10,
		)

		organizadorConteudo = wx.BoxSizer(wx.HORIZONTAL)

		# ----------------------------------------------------
		# EDITOR DE TEXTO (Sem quebra de linha visual)
		# ----------------------------------------------------

		organizadorEditor = wx.BoxSizer(wx.VERTICAL)

		self.controleTexto = wx.TextCtrl(
			self,
			value=textoAreaTransferencia,
			style=wx.TE_MULTILINE | wx.TE_DONTWRAP | wx.HSCROLL,
		)

		self.controleTexto.SetName("Texto para edição")

		organizadorEditor.Add(
			self.controleTexto,
			1,
			wx.EXPAND | wx.ALL,
			5,
		)

		organizadorConteudo.Add(
			organizadorEditor,
			3,
			wx.EXPAND | wx.ALL,
			5,
		)

		# ----------------------------------------------------
		# HISTÓRICO
		# ----------------------------------------------------

		organizadorHistorico = wx.BoxSizer(wx.VERTICAL)

		rotuloHistorico = wx.StaticText(
			self,
			label="Últimos 10 textos copiados",
		)

		organizadorHistorico.Add(
			rotuloHistorico,
			0,
			wx.ALL,
			5,
		)

		self.listaHistorico = wx.ListBox(
			self,
			choices=[],
			style=wx.LB_SINGLE,
		)

		self.listaHistorico.SetName(
			"Histórico dos últimos 10 textos copiados",
		)

		organizadorHistorico.Add(
			self.listaHistorico,
			1,
			wx.EXPAND | wx.ALL,
			5,
		)

		instrucaoHistorico = wx.StaticText(
			self,
			label="Selecione um texto e pressione ENTER para editar.",
		)

		organizadorHistorico.Add(
			instrucaoHistorico,
			0,
			wx.ALL,
			5,
		)

		organizadorConteudo.Add(
			organizadorHistorico,
			2,
			wx.EXPAND | wx.ALL,
			5,
		)

		organizadorPrincipal.Add(
			organizadorConteudo,
			1,
			wx.EXPAND,
		)

		# ----------------------------------------------------
		# BOTÕES
		# ----------------------------------------------------

		organizadorBotoes = wx.BoxSizer(wx.HORIZONTAL)

		self.botaoFormatar = wx.Button(
			self,
			label="Formatar",
		)

		self.botaoFormatar.Bind(
			wx.EVT_BUTTON,
			self.formatarConteudo,
		)

		organizadorBotoes.Add(
			self.botaoFormatar,
			0,
			wx.ALL,
			5,
		)

		botaoSalvar = wx.Button(
			self,
			label=_("Salvar (Ctrl+S)"),
		)

		self.botaoSalvarComo = wx.Button(
			self,
			label=_("Salvar como (Ctrl+Shift+S)"),
		)

		botaoCancelar = wx.Button(
			self,
			wx.ID_CANCEL,
			"Cancelar (Esc)",
		)

		organizadorBotoes.Add(
			botaoSalvar,
			0,
			wx.ALL,
			5,
		)

		organizadorBotoes.Add(
			self.botaoSalvarComo,
			0,
			wx.ALL,
			5,
		)

		organizadorBotoes.Add(
			botaoCancelar,
			0,
			wx.ALL,
			5,
		)

		organizadorPrincipal.Add(
			organizadorBotoes,
			0,
			wx.ALIGN_RIGHT | wx.ALL,
			5,
		)

		self.SetSizer(organizadorPrincipal)

		# ----------------------------------------------------
		# EVENTOS
		# ----------------------------------------------------

		self.Bind(wx.EVT_CHAR_HOOK, self.aoPressionarTecla)

		self.controleTexto.Bind(wx.EVT_TEXT, self.aoTextoAlterado)

		botaoSalvar.Bind(wx.EVT_BUTTON, self.salvarEFechar)
		self.botaoSalvarComo.Bind(wx.EVT_BUTTON, self.salvarComoArquivo)
		botaoCancelar.Bind(wx.EVT_BUTTON, self.cancelarEFechar)

		self.atualizarBotaoFormatar()
		self.definirHistorico(historico)

		self.controleTexto.SetFocus()
		self.controleTexto.SetInsertionPointEnd()

	# --------------------------------------------------------
	# ATUALIZAÇÃO DO HISTÓRICO
	# --------------------------------------------------------

	def definirHistorico(self, historico):
		self.historico = list(historico)
		opcoes = []

		for indice, texto in enumerate(self.historico):
			previsao = EXPRESSAO_ESPACOS_EM_BRANCO.sub(" ", texto).strip()
			if len(previsao) > 100:
				previsao = previsao[:100] + "..."

			opcoes.append(f"{indice + 1}. {previsao}")

		self.listaHistorico.Set(opcoes)

	# --------------------------------------------------------
	# CARREGAMENTO DE UM TEXTO DO HISTÓRICO
	# --------------------------------------------------------

	def carregarItemHistorico(self):
		indice = self.listaHistorico.GetSelection()

		if indice == wx.NOT_FOUND:
			ui.message("Nenhum texto selecionado.")
			return

		if indice >= len(self.historico):
			return

		textoSelecionado = self.historico[indice]
		self.controleTexto.SetValue(textoSelecionado)
		self.atualizarBotaoFormatar()

		self.controleTexto.SetFocus()
		self.controleTexto.SetInsertionPointEnd()

		ui.message("Texto carregado para edição.")

	# --------------------------------------------------------
	# DETECÇÃO DINÂMICA DE FORMATO
	# --------------------------------------------------------

	def aoTextoAlterado(self, evento):
		"""Atrasa a atualização do formato para evitar trabalho a cada tecla."""
		if self._temporizadorFormato and self._temporizadorFormato.IsRunning():
			self._temporizadorFormato.Stop()

		self._temporizadorFormato = wx.CallLater(250, self.atualizarBotaoFormatar)
		evento.Skip()

	def atualizarBotaoFormatar(self):
		self.formatoDetectado = detectarFormato(self.controleTexto.GetValue())

		nomesFormatos = {
			"json": "Formatar JSON",
			"xml": "Formatar XML",
			"sql": "Formatar SQL",
		}

		if self.formatoDetectado:
			self.botaoFormatar.SetLabel(nomesFormatos[self.formatoDetectado])
			self.botaoFormatar.Show()
		else:
			self.botaoFormatar.Hide()

		self.Layout()

	# --------------------------------------------------------
	# FORMATAÇÃO DO CONTEÚDO
	# --------------------------------------------------------

	def formatarConteudo(self, evento=None):
		"""Aplica a formatação ao texto editável sem escrever na área de transferência."""
		texto = self.controleTexto.GetValue()

		try:
			if self.formatoDetectado == "json":
				analisado = json.loads(texto)
				textoFormatado = json.dumps(analisado, indent=4, ensure_ascii=False)
				mensagem = "JSON formatado com sucesso!"

			elif self.formatoDetectado == "xml":
				textoFormatado = formatarXML(texto)
				mensagem = "XML formatado com sucesso!"

			elif self.formatoDetectado == "sql":
				textoFormatado = formatarSQL(texto)
				mensagem = "SQL formatado com sucesso!"

			else:
				ui.message("Nenhum formato compatível identificado.")
				return

			self.controleTexto.SetValue(textoFormatado)
			self.controleTexto.SetInsertionPoint(0)
			self.controleTexto.SetFocus()
			self.atualizarBotaoFormatar()

			ui.message(mensagem)

		except json.JSONDecodeError as erro:
			ui.message(f"JSON inválido. Linha {erro.lineno}, coluna {erro.colno}.")
			self.controleTexto.SetFocus()

		except Exception:
			logHandler.log.error("Erro ao formatar conteúdo", exc_info=True)
			ui.message("Não foi possível formatar o conteúdo.")
			self.controleTexto.SetFocus()

	# --------------------------------------------------------
	# CONTROLE DE TECLADO
	# --------------------------------------------------------

	def aoPressionarTecla(self, evento):
		"""Centraliza os atalhos do editor e a navegação pela lista de histórico."""
		codigoTecla = evento.GetKeyCode()
		modificadores = evento.GetModifiers()

		# ENTER na lista carrega o texto selecionado
		if codigoTecla in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER) and self.listaHistorico.HasFocus():
			self.carregarItemHistorico()
			return

		# Ctrl+Shift+S salva uma cópia em arquivo sem fechar o editor.
		if modificadores == (wx.MOD_CONTROL | wx.MOD_SHIFT) and codigoTecla in (ord("S"), ord("s")):
			evento.StopPropagation()
			self.salvarComoArquivo()
			return

		# Ctrl+S atualiza a área de transferência e fecha o editor.
		if modificadores == wx.MOD_CONTROL and codigoTecla in (ord("S"), ord("s")):
			evento.StopPropagation()
			self.salvarEFechar()
			return

		# Ctrl+Shift+F formata o conteúdo
		if modificadores == (wx.MOD_CONTROL | wx.MOD_SHIFT) and codigoTecla in (ord("F"), ord("f")):
			evento.StopPropagation()
			self.formatarConteudo()
			return

		# ESC cancela e fecha (Padrão de acessibilidade)
		if codigoTecla == wx.WXK_ESCAPE:
			evento.StopPropagation()
			self.cancelarEFechar()
			return

		evento.Skip()

	# --------------------------------------------------------
	# SALVAR
	# --------------------------------------------------------

	def salvarEFechar(self, evento=None):
		texto = self.controleTexto.GetValue()

		try:
			api.copyToClip(texto)
			self.EndModal(wx.ID_OK)

		except Exception:
			logHandler.log.error(
				"Erro ao atualizar a área de transferência",
				exc_info=True,
			)
			ui.message("Não foi possível atualizar a área de transferência.")

	def salvarComoArquivo(self, evento=None):
		try:
			salvamento_arquivo.salvarComoArquivo(
				self,
				self.controleTexto.GetValue(),
				self.formatoDetectado,
			)
		finally:
			self.controleTexto.SetFocus()

	# --------------------------------------------------------
	# CANCELAR
	# --------------------------------------------------------

	def cancelarEFechar(self, evento=None):
		if self._temporizadorFormato and self._temporizadorFormato.IsRunning():
			self._temporizadorFormato.Stop()
		self.EndModal(wx.ID_CANCEL)


# ============================================================
# PLUGIN GLOBAL
# ============================================================


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	def __init__(self):
		super().__init__()

		self.dialogoAtivo = None
		self.historicoAreaTransferencia = []
		self.ultimoTextoAreaTransferencia = None
		self.encerrado = False

		try:
			textoInicial = api.getClipData() or ""
		except Exception:
			textoInicial = ""

		self.registrarAreaTransferencia(textoInicial)

		# Inicia o monitoramento periódico
		wx.CallAfter(self.agendarVerificacaoAreaTransferencia)

	# --------------------------------------------------------
	# REGISTRO DO HISTÓRICO
	# --------------------------------------------------------

	def registrarAreaTransferencia(self, texto):
		"""Mantém no máximo dez textos distintos em memória e atualiza o diálogo aberto."""
		if not texto:
			return

		if not self.historicoAreaTransferencia or self.historicoAreaTransferencia[0] != texto:
			self.historicoAreaTransferencia.insert(0, texto)
			self.historicoAreaTransferencia = self.historicoAreaTransferencia[:10]

			if self.dialogoAtivo is not None:
				self.dialogoAtivo.definirHistorico(self.historicoAreaTransferencia)

	# --------------------------------------------------------
	# MONITORAMENTO DA ÁREA DE TRANSFERÊNCIA
	# --------------------------------------------------------

	def agendarVerificacaoAreaTransferencia(self):
		if self.encerrado:
			return

		# Verificação com intervalo de 1000 ms para evitar bloqueios de sistema
		self.temporizadorAreaTransferencia = wx.CallLater(
			1000,
			self.verificarAreaTransferencia,
		)

	def verificarAreaTransferencia(self):
		"""Monitora mudanças sem persistir ou transmitir o conteúdo."""
		if self.encerrado:
			return

		try:
			try:
				textoAtual = api.getClipData() or ""
			except Exception:
				textoAtual = ""

			if textoAtual != self.ultimoTextoAreaTransferencia:
				self.ultimoTextoAreaTransferencia = textoAtual
				self.registrarAreaTransferencia(textoAtual)

		except Exception:
			logHandler.log.error(
				"Erro ao monitorar a área de transferência",
				exc_info=True,
			)

		self.agendarVerificacaoAreaTransferencia()

	# --------------------------------------------------------
	# ATALHO PRINCIPAL
	# --------------------------------------------------------

	@script(
		description="Abre o editor da área de transferência",
		gesture="kb:NVDA+shift+c",
	)
	def script_clipboardEditor(self, gesto):
		wx.CallAfter(self.abrirEditor)

	# --------------------------------------------------------
	# ABERTURA DO EDITOR
	# --------------------------------------------------------

	def abrirEditor(self):
		"""Impede a abertura concorrente sem descartar edição sem confirmação."""
		if self.dialogoAtivo is not None:
			dialogoAnterior = self.dialogoAtivo

			resposta = wx.MessageBox(
				"Já existe uma edição aberta.\n\nDeseja descartar a edição atual e abrir um novo texto?",
				"Editor da área de transferência",
				wx.YES_NO | wx.ICON_QUESTION | wx.NO_DEFAULT,
				dialogoAnterior,
			)

			if resposta != wx.YES:
				dialogoAnterior.Raise()
				dialogoAnterior.SetFocus()
				return

			self.dialogoAtivo = None
			dialogoAnterior.EndModal(wx.ID_CANCEL)

			wx.CallAfter(self.abrirEditor)
			return

		dialogo = None

		try:
			try:
				textoAreaTransferencia = api.getClipData() or ""
			except Exception:
				textoAreaTransferencia = ""

			self.ultimoTextoAreaTransferencia = textoAreaTransferencia
			self.registrarAreaTransferencia(textoAreaTransferencia)

			dialogo = DialogoEditorAreaTransferencia(
				gui.mainFrame,
				textoAreaTransferencia,
				self.historicoAreaTransferencia,
			)

			self.dialogoAtivo = dialogo
			resultado = dialogo.ShowModal()

			if resultado == wx.ID_OK:
				ui.message("Área de transferência atualizada!")
			else:
				ui.message("Edição cancelada.")

		except Exception:
			logHandler.log.error("Erro no Clipboard Editor", exc_info=True)
			ui.message("Erro ao executar o editor da área de transferência.")

		finally:
			if dialogo is not None:
				if self.dialogoAtivo is dialogo:
					self.dialogoAtivo = None
				dialogo.Destroy()

	# --------------------------------------------------------
	# ENCERRAMENTO DO PLUGIN
	# --------------------------------------------------------

	def terminate(self):
		self.encerrado = True

		if hasattr(self, "temporizadorAreaTransferencia") and self.temporizadorAreaTransferencia.IsRunning():
			self.temporizadorAreaTransferencia.Stop()

		super().terminate()

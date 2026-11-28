import os

import wx
import ui
import logHandler


EXTENSOES_FORMATO = {
	"txt": "txt",
	"json": "json",
	"xml": "xml",
	"sql": "sql",
}

INDICES_FILTRO = {
	"txt": 0,
	"json": 1,
	"xml": 2,
	"sql": 3,
}


def salvarComoArquivo(pai, texto, formatoDetectado=None):
	"""Abre o diálogo nativo e salva o texto sem modificar a área de transferência."""
	extensaoSugerida = EXTENSOES_FORMATO.get(formatoDetectado, "txt")
	indiceFiltro = INDICES_FILTRO.get(formatoDetectado, 0)
	nomeSugerido = f"clipboard.{extensaoSugerida}"
	filtros = _(
		"Texto (*.txt)|*.txt|JSON (*.json)|*.json|XML (*.xml)|*.xml|"
		"SQL (*.sql)|*.sql|Todos os arquivos (*.*)|*.*",
	)

	dialogo = wx.FileDialog(
		pai,
		message=_("Salvar como"),
		defaultFile=nomeSugerido,
		wildcard=filtros,
		style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
	)

	try:
		dialogo.SetFilterIndex(indiceFiltro)
		if dialogo.ShowModal() != wx.ID_OK:
			ui.message(_("Salvamento em arquivo cancelado."))
			return None

		caminho = dialogo.GetPath()
		indiceFiltroSelecionado = dialogo.GetFilterIndex()
	finally:
		dialogo.Destroy()

	if not os.path.splitext(caminho)[1]:
		extensoesPorFiltro = ("txt", "json", "xml", "sql")
		if indiceFiltroSelecionado < len(extensoesPorFiltro):
			extensaoSugerida = extensoesPorFiltro[indiceFiltroSelecionado]
		caminho = f"{caminho}.{extensaoSugerida}"

	try:
		with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
			arquivo.write(texto)
	except OSError as erro:
		logHandler.log.error(
			"Erro ao salvar o arquivo %s",
			caminho,
			exc_info=True,
		)
		ui.message(_("Não foi possível salvar o arquivo: {erro}").format(erro=erro))
		return False

	ui.message(_("Arquivo salvo: {caminho}").format(caminho=caminho))
	return True

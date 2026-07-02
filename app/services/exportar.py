import io
from openpyxl import Workbook
from openpyxl.styles import Font


def exportar_tabla_excel(categoria_nombre, tabla):
    wb = Workbook()
    ws = wb.active
    ws.title = "Tabla de posiciones"

    headers = ["Pos", "Equipo", "PJ", "PG", "PE", "PP", "GF", "GC", "DG", "Pts"]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)

    for i, s in enumerate(tabla, start=1):
        ws.append([
            i, s["equipo"].nombre, s["pj"], s["pg"], s["pe"], s["pp"],
            s["gf"], s["gc"], s["dg"], s["pts"],
        ])

    for col in ws.columns:
        max_len = max(len(str(c.value)) for c in col if c.value is not None)
        ws.column_dimensions[col[0].column_letter].width = max_len + 4

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


def exportar_goleadores_excel(top):
    wb = Workbook()
    ws = wb.active
    ws.title = "Goleadores"
    ws.append(["Pos", "Jugador", "Equipo", "Goles"])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for i, item in enumerate(top, start=1):
        ws.append([i, item["jugador"].nombre, item["jugador"].equipo.nombre, item["goles"]])

    for col in ws.columns:
        max_len = max(len(str(c.value)) for c in col if c.value is not None)
        ws.column_dimensions[col[0].column_letter].width = max_len + 4

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


def exportar_valla_excel(top):
    wb = Workbook()
    ws = wb.active
    ws.title = "Valla menos vencida"
    ws.append(["Pos", "Equipo", "PJ", "GC"])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for i, s in enumerate(top, start=1):
        ws.append([i, s["equipo"].nombre, s["pj"], s["gc"]])

    for col in ws.columns:
        max_len = max(len(str(c.value)) for c in col if c.value is not None)
        ws.column_dimensions[col[0].column_letter].width = max_len + 4

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf

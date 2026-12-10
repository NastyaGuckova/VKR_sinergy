import datetime
from .models import *
import datetime
from fpdf import FPDF

def search_cell(today):
    abc = ['0','A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P','Q', 'R', 'S', 'T', 'U','V','W', 'X', 'Y','Z' ]
    nomer_day = today - datetime.date(today.year, 1, 1)
    if nomer_day.days <= 26:
        celll = abc[int(nomer_day.days) + 1]
    else:
        por_celoe = int(nomer_day.days) // len(abc)
        por_ost = int(nomer_day.days) % len(abc) + 3
        celll = abc[por_celoe] + abc[por_ost]
    return celll


def Create_pdf_and_savefolder(spisok_copy, today,category_sensors):
    pdf = FPDF()
    pdf.add_page()
    pdf.add_font("dejavu-sans", style="", fname="E:\sensors\sensors\DejaVuSansCondensed.ttf")
    datet = today.strftime("%d.%m.%Y")
    pdf.set_font("dejavu-sans", size=8)
    pdf.cell(10, txt="п.Ванино",  align="C")
    pdf.cell(181, txt="Угольный терминал", align="R")
    pdf.ln(3)
    pdf.cell(12, txt=datet,  align="C", )
    pdf.cell(177, txt="'Дальтрансуголь'", align="R")
    pdf.ln(15)
    pdf.set_font("dejavu-sans", size=9)
    pdf.cell(193, txt="АКТ  О ПРОВЕДЕНИИ ПРОВЕРКИ РАБОТОСПОСОБНОСТИ ДАТЧИКОВ ПЕРЕПОЛНЕНИЯ БУНКЕРОВ",  align="C", ln=1)
    pdf.ln(15)        
    TABLE_DATA = [["Наименование оборудования",'Датчик', "Примечание"]]
    i = 1
    while i <= len(spisok_copy)//2 :
        i_str = str(i)
        if spisok_copy['prim' + i_str] !='':
            slovar = []
            senso = Sensor.objects.get(pk = spisok_copy['idd' + i_str])
            slovar.append(category_sensors.name)
            slovar.append(senso.name)
            slovar.append(spisok_copy['prim' + i_str])
            TABLE_DATA.append(slovar)
            i = i + 1 
    with pdf.table(first_row_as_headings=False) as table:
        for data_row in TABLE_DATA:
            row = table.row()
            for datum in data_row:
                row.cell(datum)
    pdf.ln(15)
    pdf.cell(193, txt="Пользовтель")   
    pdf.image("wallhaven-q6x317.jpg", x=40, w=20, h=10)        
    pdf.output("htmla.pdf")
    print('pdf готов')
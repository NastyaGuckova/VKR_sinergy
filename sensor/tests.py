from django.test import TestCase

# Create your tests here.
'''
jkbaeyrbjyfkmyjcnm

        pdf.cell(193, txt="АКТ  О ПРОВЕДЕНИИ ПРОВЕРКИ РАБОТОСПОСОБНОСТИ ДАТЧИКОВ ПЕРЕПОЛНЕНИЯ БУНКЕРОВ",  align="C", ln=1)
        pdf.ln(15)
        table = """<table  align="center" width="50%">
    <thead><tr><th width="30%">Header 1</th><th width="70%">header 2</th></tr></thead>
    <tbody>
    <tr><td>cell 1</td><td>cell 2</td></tr>
    <tr><td>cell 2</td><td>cell 3</td></tr>
    </tbody>
    </table>"""
'''
'''

pdf.write_html("""
        <font color="#00ff00" face="dejavu-sans">
        <font color="#000000">
        <font size="8">
            <p>""" + datet +""" <br/> Угольный терминал <br/> "Дальтрансуголь"</p>
        </font>    
        <br/>
        <br/>
        
        <font size="12">
            <p align="center">АКТ  О ПРОВЕДЕНИИ ПРОВЕРКИ РАБОТОСПОСОБНОСТИ ДАТЧИКОВ ПЕРЕПОЛНЕНИЯ БУНКЕРОВ</p>    
        </font>
        </font>
        </font>                   
  <br/>
    <br/>
    <br/>
    <br/>
    <font color="#00ff00" face="dejavu-sans">
    <p>
        <table border='1' width="75%">
      <thead>
        
        </tr>
      </thead>
      <tbody border="1">
        <tr border="1">
          <td  border="1">1</td>
          <td  border="1">1</td>
          <td>Alice</td>
        </tr>
        <tr>
          <td>2</td>
          <td>Bob</td>
          <td>2</td>
        </tr>
      </tbody>
    </table>
    </p>
    </font>     
 ''' 

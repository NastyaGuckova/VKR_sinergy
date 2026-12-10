import smtplib      
from email.mime.multipart import MIMEMultipart      # Многокомпонентный объект
from email.mime.text import MIMEText



def send_email(message, topic,recipients):

    html = f'''\
    <html>
    <body>
    '''
    
    html = html + f'''\
    {message}
    <br> <p>Сообщение сгенирировано автоматически, отвечать на него не нужно</p> 
    
    
    </body>
    </html>
    '''  
    addr_from = "ASU_service@ntk-corp.ru"                 
    password  = "Hfabr_d_25Ktnybdx`vybdbyJEdfnsq!LF/"   
    recipientss = recipients                     
    msg = MIMEMultipart()                              
    msg['From']    = addr_from          
    msg['To']      = ", ".join(recipientss)                         
    msg['Subject'] = topic
    msg.attach(MIMEText(html, 'html', 'utf-8'))   
    print(html) 
    server = smtplib.SMTP('dtu-mail1.suek.ru', 25)   
    server.starttls()                                    
    server.login('ASU_service@suek.ru', password)                   
    server.send_message(msg)                            
    server.quit()
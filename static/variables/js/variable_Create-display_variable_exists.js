
document.addEventListener('DOMContentLoaded', function () {
    //const VARIABLE_AJAX_URL = "{% url 'variable_detail_ajax' 0 %}";
    const params = new URLSearchParams(window.location.search);
    const variableId = params.get('open_variable');

    if (!variableId) return;

    // открываем popup
    const popup = document.getElementById('menu2');
    popup.classList.add('right_menu_active');

    fetch(VARIABLE_AJAX_URL.replace('0', variableId))
            .then(res => res.json())
            .then(data => {

                document.getElementById('popup-title').textContent = data.name;

                document.getElementById('popup-variable').innerHTML = `
                <form action="" method="post" enctype="multipart/form-data">
                            <input type="hidden" name="csrfmiddlewaretoken" value="${CSRF_TOKEN}"> 
                    <div class="table table_task" style="box-shadow: none; padding-left: 0; ">
                        
                        <div class="tr">
                            <div class="td">Назначение:</div>
                            <div class="td" id="td-assignment">  ${data.assignment || '—'}</div>
                        </div>
                        <div class="tr">
                            <div class="td">Начальное значение:</div>
                            <div class="td" id="td-initial"> ${data.initial_value || '—'} ${data.unit}</div>
                        </div>
                        <div class="tr">
                            <div class="td">Установленное значение:</div>
                            <div class="td" id="td-set"> ${data.set_value || '—'} ${data.unit}</div>
                        </div>
                        <div class="tr">
                            <div class="td">Расположение:</div>
                            <div class="td" id="td-location"> ${data.location_project || '—'}</div>
                        </div> 
                        
                             
                         <div class="tr">
                             <input  value="${data.id || '—'}" class="material-input" name="id_varieble" required
                            placeholder=" " style="display:none;">
                            <div class="td" >Введите новое значение</div>
                            <div class="td" id="td-new-value"> <input value="" class="material-input" name="new_value" required
                            placeholder=" "></div>
                        </div>  
                        <div class="tr">
            
                            <div class="td">Введите причину</div>
                            <div class="td" id="td-reason"> <input value="" class="material-input" name="reason" required
                            placeholder=" "></div>
                        </div>  
                        <div class="tr">
            
                            <div class="td">Выберите файл</div>
                            <div class="td"> <input value="" type="file" class="material-input" name="reason_file" 
                            placeholder=" "></div>
                        </div>  
                    </div> 
                    <button type="submit" style="width:163px" class="material-button">Сохранить</button> 
                    </form> 
                    <br>
                    <div style="display:flex; gap:10px; padding-left: 0; flex-direction: row; ">
                        <button  style="width:190px" id="edit-btn" class="material-button">Редактировать</button> 
                    
                        <form action="" method="post" enctype="multipart/form-data" >
                            {% csrf_token %}
                                <input   class="material-input" name="restore-form" 
                                    placeholder=" " style="display:none;">
                                <input  value="${data.id || '—'}" class="material-input" name="id_varieble" required
                                    placeholder=" " style="display:none;">
                            <button type="submit" style="width:220px" class="material-button">Вернуть значение</button>  
                    </form>
                    
                            <button  id="archive_btn"  style="width:190px" class="material-button">В архив </button>  
                    
                    </div>
                    <div id="archive_manager"  >
                        
                    </div>
                `;

                const historyContainer = document.getElementById('popup-history');

if (!data.history || !data.history.length) {
    historyContainer.innerHTML = 'История пуста';
} else {
    historyContainer.innerHTML = `
        <div class="tr">
            <div class="th">Дата изменения:</div>
            <div class="th">Кем изменено:</div>
            <div class="th">Старое значение:</div>
            <div class="th">Новое значение:</div>
            <div class="th">Причина:</div>
            <div class="th">Файл:</div>
        </div>

        ${data.history.map(h => `
            <div class="tr">
                <div class="td">${h.date || '—'}</div>
                <div class="td">${h.user || '—'}</div>
                <div class="td">${h.old_value || '—'}</div>
                <div class="td">${h.new_value || '—'}</div>
                <div class="td">${h.reason_text || '—'}</div>
                <div class="td">
                    ${h.reason_file 
                        ? `<a href="${h.reason_file}" target="_blank">Файл</a>` 
                        : '—'}
                </div>
            </div>
        `).join('')}
    `;
}

            });
    })

    
;

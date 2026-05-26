HTML_TABLES = '''
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Данные из JSON - Массивы строк с чекбоксами</title>
</head>
<body>
    <h1>Данные из JSON файла</h1>
    <h3>Формат: словарь словарей списков (массивы строк)</h3>
    
    <div id="content">
        <p>Загрузка данных...</p>
    </div>

    <script>
        // Функция для отображения данных
        function displayData(data) {
            const contentDiv = document.getElementById('content');
            contentDiv.innerHTML = '';

            // Перебираем все страницы (первый уровень словаря)
            for (const [pageName, tables] of Object.entries(data)) {
                // Создаем секцию для страницы
                const pageSection = document.createElement('div');
                pageSection.style.marginBottom = '30px';
                pageSection.style.border = '2px solid #333';
                pageSection.style.padding = '15px';
                pageSection.style.backgroundColor = '#f9f9f9';
                
                const pageTitle = document.createElement('h2');
                pageTitle.textContent = pageName;
                pageTitle.style.backgroundColor = '#ddd';
                pageTitle.style.padding = '10px';
                pageTitle.style.margin = '-15px -15px 15px -15px';
                pageSection.appendChild(pageTitle);
                
                // Перебираем все таблицы на странице
                for (const [tableName, tableData] of Object.entries(tables)) {
                    const tableContainer = document.createElement('div');
                    tableContainer.style.marginBottom = '20px';
                    tableContainer.style.border = '1px solid #999';
                    tableContainer.style.padding = '10px';
                    tableContainer.style.backgroundColor = '#fff';
                    
                    // Чекбокс для всей таблицы
                    const tableCheckbox = document.createElement('input');
                    tableCheckbox.type = 'checkbox';
                    tableCheckbox.id = `${pageName}_${tableName}_checkbox`;
                    tableCheckbox.setAttribute('data-page', pageName);
                    tableCheckbox.setAttribute('data-table', tableName);
                    
                    const tableLabel = document.createElement('label');
                    tableLabel.htmlFor = `${pageName}_${tableName}_checkbox`;
                    tableLabel.innerHTML = `<strong>${tableName}</strong> (${tableData.length - 1} записей данных)`;
                    tableLabel.style.fontSize = '18px';
                    tableLabel.style.marginLeft = '5px';
                    
                    const headerDiv = document.createElement('div');
                    headerDiv.style.marginBottom = '10px';
                    headerDiv.style.padding = '5px';
                    headerDiv.style.backgroundColor = '#e0e0e0';
                    headerDiv.appendChild(tableCheckbox);
                    headerDiv.appendChild(tableLabel);
                    tableContainer.appendChild(headerDiv);
                    
                    // Создаем HTML таблицу для отображения данных
                    if (tableData && tableData.length > 0) {
                        const dataTable = document.createElement('table');
                        dataTable.style.width = '100%';
                        dataTable.style.borderCollapse = 'collapse';
                        dataTable.style.marginTop = '10px';
                        dataTable.style.fontFamily = 'monospace';
                        dataTable.style.fontSize = '14px';
                        
                        // Проверяем, является ли первая строка заголовком
                        const hasHeader = tableData[0] && Array.isArray(tableData[0]);
                        
                        // Создаем тело таблицы
                        const tbody = document.createElement('tbody');
                        
                        tableData.forEach((row, rowIndex) => {
                            const tr = document.createElement('tr');
                            
                            // Стилизация строк
                            if (rowIndex === 0 && hasHeader) {
                                // Первая строка как заголовок
                                tr.style.backgroundColor = '#f2f2f2';
                                tr.style.fontWeight = 'bold';
                            } else if (rowIndex % 2 === 0) {
                                tr.style.backgroundColor = '#fff';
                            } else {
                                tr.style.backgroundColor = '#f9f9f9';
                            }
                            
                            // Создаем ячейки для каждого элемента массива
                            row.forEach(cellData => {
                                const td = document.createElement('td');
                                td.textContent = cellData;
                                td.style.border = '1px solid #ddd';
                                td.style.padding = '8px';
                                td.style.textAlign = 'left';
                                
                                // Для первой строки делаем текст жирным
                                if (rowIndex === 0 && hasHeader) {
                                    td.style.fontWeight = 'bold';
                                    td.style.backgroundColor = '#e8e8e8';
                                }
                                
                                tr.appendChild(td);
                            });
                            
                            tbody.appendChild(tr);
                        });
                        
                        dataTable.appendChild(tbody);
                        tableContainer.appendChild(dataTable);
                        
                        // Добавляем информацию о количестве строк
                        const info = document.createElement('p');
                        info.style.marginTop = '10px';
                        info.style.fontSize = '12px';
                        info.style.color = '#666';
                        info.textContent = `Всего строк: ${tableData.length} (включая заголовок)`;
                        tableContainer.appendChild(info);
                        
                    } else {
                        const emptyMsg = document.createElement('p');
                        emptyMsg.textContent = 'Нет данных';
                        emptyMsg.style.fontStyle = 'italic';
                        tableContainer.appendChild(emptyMsg);
                    }
                    
                    pageSection.appendChild(tableContainer);
                }
                
                contentDiv.appendChild(pageSection);
            }
            
            // Добавляем кнопки управления
            addControlButtons();
        }

        // Функция для добавления кнопок управления
        function addControlButtons() {
            const controlDiv = document.createElement('div');
            controlDiv.style.marginTop = '20px';
            controlDiv.style.padding = '15px';
            controlDiv.style.backgroundColor = '#f0f0f0';
            controlDiv.style.border = '2px solid #333';
            
            const selectAllBtn = document.createElement('button');
            selectAllBtn.textContent = 'Выбрать все таблицы';
            selectAllBtn.onclick = () => toggleAllCheckboxes(true);
            selectAllBtn.style.marginRight = '10px';
            selectAllBtn.style.padding = '10px';
            selectAllBtn.style.fontSize = '14px';
            
            const deselectAllBtn = document.createElement('button');
            deselectAllBtn.textContent = 'Снять все выделения';
            deselectAllBtn.onclick = () => toggleAllCheckboxes(false);
            deselectAllBtn.style.marginRight = '10px';
            deselectAllBtn.style.padding = '10px';
            deselectAllBtn.style.fontSize = '14px';
            
            const showSelectedBtn = document.createElement('button');
            showSelectedBtn.textContent = 'Показать выбранные таблицы';
            showSelectedBtn.onclick = showSelectedTables;
            showSelectedBtn.style.marginRight = '10px';
            showSelectedBtn.style.padding = '10px';
            showSelectedBtn.style.fontSize = '14px';
            
            const exportSelectedBtn = document.createElement('button');
            exportSelectedBtn.textContent = 'Экспорт выбранных таблиц';
            exportSelectedBtn.onclick = exportSelectedTables;
            exportSelectedBtn.style.padding = '10px';
            exportSelectedBtn.style.fontSize = '14px';
            
            controlDiv.appendChild(selectAllBtn);
            controlDiv.appendChild(deselectAllBtn);
            controlDiv.appendChild(showSelectedBtn);
            controlDiv.appendChild(exportSelectedBtn);
            
            document.getElementById('content').appendChild(controlDiv);
        }
        
        // Функция для выбора/снятия всех чекбоксов
        function toggleAllCheckboxes(checked) {
            const checkboxes = document.querySelectorAll('input[type="checkbox"][id$="_checkbox"]');
            checkboxes.forEach(checkbox => {
                checkbox.checked = checked;
            });
        }
        
        // Функция для отображения выбранных таблиц
        function showSelectedTables() {
            const selectedTables = [];
            const checkboxes = document.querySelectorAll('input[type="checkbox"][id$="_checkbox"]:checked');
            
            checkboxes.forEach(checkbox => {
                const pageName = checkbox.getAttribute('data-page');
                const tableName = checkbox.getAttribute('data-table');
                selectedTables.push({ page: pageName, table: tableName });
            });
            
            // Создаем или обновляем блок с результатами
            let resultDiv = document.getElementById('selectedResults');
            if (!resultDiv) {
                resultDiv = document.createElement('div');
                resultDiv.id = 'selectedResults';
                document.getElementById('content').appendChild(resultDiv);
            }
            
            resultDiv.style.marginTop = '20px';
            resultDiv.style.padding = '15px';
            resultDiv.style.backgroundColor = '#e8f4e8';
            resultDiv.style.border = '2px solid #4CAF50';
            
            if (selectedTables.length > 0) {
                let resultHTML = '<h3>Выбранные таблицы:</h3><ul>';
                selectedTables.forEach(item => {
                    resultHTML += `<li><strong>${item.page}</strong> → ${item.table}</li>`;
                });
                resultHTML += '</ul>';
                
                // Добавляем кнопку для просмотра данных выбранных таблиц
                resultHTML += '<button onclick="viewSelectedTableData()" style="margin-top: 10px; padding: 8px; margin-right: 10px;">Показать данные выбранных таблиц</button>';
                resultHTML += '<button onclick="exportToCSV()" style="margin-top: 10px; padding: 8px;">Экспорт в CSV</button>';
                resultDiv.innerHTML = resultHTML;
            } else {
                resultDiv.innerHTML = '<h3>Ни одна таблица не выбрана</h3>';
            }
        }
        
        // Функция для просмотра данных выбранных таблиц
        function viewSelectedTableData() {
            const selectedTables = [];
            const checkboxes = document.querySelectorAll('input[type="checkbox"][id$="_checkbox"]:checked');
            
            checkboxes.forEach(checkbox => {
                const pageName = checkbox.getAttribute('data-page');
                const tableName = checkbox.getAttribute('data-table');
                
                // Находим данные из jsonData
                if (jsonData[pageName] && jsonData[pageName][tableName]) {
                    selectedTables.push({
                        page: pageName,
                        table: tableName,
                        data: jsonData[pageName][tableName]
                    });
                }
            });
            
            // Создаем новое окно для отображения
            const dataWindow = window.open('', '_blank', 'width=1000,height=600');
            dataWindow.document.write('<html><head><title>Данные выбранных таблиц</title>');
            dataWindow.document.write('<style>body { font-family: monospace; } pre { background: #f4f4f4; padding: 10px; }</style>');
            dataWindow.document.write('</head><body>');
            dataWindow.document.write('<h1>Данные выбранных таблиц</h1>');
            
            selectedTables.forEach(item => {
                dataWindow.document.write(`<h2>${item.page} → ${item.table}</h2>`);
                dataWindow.document.write('<table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse;">');
                
                // Отображаем таблицу
                item.data.forEach((row, idx) => {
                    dataWindow.document.write('<tr>');
                    row.forEach(cell => {
                        const tag = idx === 0 ? 'th' : 'td';
                        dataWindow.document.write(`<${tag} style="padding: 5px; ${idx === 0 ? 'background: #f0f0f0;' : ''}">${cell}</${tag}>`);
                    });
                    dataWindow.document.write('</tr>');
                });
                
                dataWindow.document.write('</table>');
                dataWindow.document.write('<pre>' + JSON.stringify(item.data, null, 2) + '</pre>');
                dataWindow.document.write('<hr>');
            });
            
            if (selectedTables.length === 0) {
                dataWindow.document.write('<p>Нет выбранных таблиц</p>');
            }
            
            dataWindow.document.write('</body></html>');
            dataWindow.document.close();
        }
        
        // Функция для экспорта выбранных таблиц
        function exportSelectedTables() {
            const selectedTables = [];
            const checkboxes = document.querySelectorAll('input[type="checkbox"][id$="_checkbox"]:checked');
            
            checkboxes.forEach(checkbox => {
                const pageName = checkbox.getAttribute('data-page');
                const tableName = checkbox.getAttribute('data-table');
                
                if (jsonData[pageName] && jsonData[pageName][tableName]) {
                    selectedTables.push({
                        name: `${pageName}_${tableName}`,
                        data: jsonData[pageName][tableName]
                    });
                }
            });
            
            if (selectedTables.length === 0) {
                alert('Нет выбранных таблиц для экспорта');
                return;
            }
            
            // Экспорт в JSON
            const exportData = {};
            selectedTables.forEach(table => {
                exportData[table.name] = table.data;
            });
            
            const dataStr = JSON.stringify(exportData, null, 2);
            const blob = new Blob([dataStr], {type: 'application/json'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'selected_tables.json';
            a.click();
            URL.revokeObjectURL(url);
        }
        
        // Функция загрузки JSON
        function loadJSON() {
            fetch('data.json')
                .then(response => response.json())
                .then(data => displayData(data))
                .catch(error => {
                    console.error('Ошибка:', error);
                    document.getElementById('content').innerHTML = 
                        '<p style="color: red;">Ошибка загрузки JSON файла</p>';
                 });
        }
        
        // Запускаем загрузку
        loadJSON();
    </script>
</body>
</html>
'''
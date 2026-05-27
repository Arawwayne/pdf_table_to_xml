const button = document.getElementById('folder');
const save = document.getElementById('xml')
let filename = null

function displayData(data) {
    const contentDiv = document.getElementById('content');
    contentDiv.innerHTML = '';
    
    let pageIndex = 0;
    for (const [pageName, tables] of Object.entries(data)) {
        pageIndex++; 
        const pageDiv = document.createElement('div');
        pageDiv.style.marginBottom = '20px';
        pageDiv.style.border = '1px solid #ccc';
        pageDiv.style.padding = '10px';
        pageDiv.setAttribute('data-page-name', pageName); 
        
        pageDiv.innerHTML = `<h2>${pageName}</h2>`;
        
        let tableIndex = 0;
        for (const [tableName, tableData] of Object.entries(tables)) {
            tableIndex++;
            
            const checkbox = document.createElement('input');
            checkbox.type = 'checkbox';
            checkbox.id = `${pageName}_${tableName}`;

            checkbox.setAttribute('data-page-index', pageIndex);
            checkbox.setAttribute('data-table-index', tableIndex);
            checkbox.classList.add('table-checkbox'); 
            
            const label = document.createElement('label');
            label.htmlFor = `${pageName}_${tableName}`;
            label.innerHTML = `<strong>${tableName}</strong> (${tableData.length} строк)`;
            
            pageDiv.appendChild(checkbox);
            pageDiv.appendChild(label);
            pageDiv.appendChild(document.createElement('br'));
            
            const htmlTable = document.createElement('table');
            htmlTable.style.border = '1px solid #ddd';
            htmlTable.style.marginLeft = '20px';
            htmlTable.style.marginTop = '5px';
            htmlTable.classList.add('data-table');
            

            htmlTable.setAttribute('data-table-name', tableName);
            
            tableData.forEach((row, idx) => {
                const tr = document.createElement('tr');
                row.forEach(cell => {
                    const cellTag = idx === 0 ? 'th' : 'td';
                    const cellElement = document.createElement(cellTag);
                    cellElement.textContent = cell;
                    cellElement.style.border = '1px solid #ddd';
                    cellElement.style.padding = '5px';
                    tr.appendChild(cellElement);
                });
                htmlTable.appendChild(tr);
            });
            
            pageDiv.appendChild(htmlTable);
            pageDiv.appendChild(document.createElement('br'));
        }
        
        contentDiv.appendChild(pageDiv);
    }
}

function listFill(path){
    let route = '/get_folder'
    if (path){
        route += '/'+ encodeURIComponent(path);
    }

    fetch(route)
        .then(response => {
            if (!response.ok) {
                button.disabled = false;
                throw new Error('Ошибка HTTP: ' + response.status);
            }
            button.disabled = false;
            return response.json();
        })
        .then()
        .then(data => {
            if (data.error) {
                button.disabled = false;
                throw new Error(data.error); // Выбрасываем ошибку из JSON
            }
            const listElement = document.getElementById('dirList');
            const upper = document.createElement('li')
            const upper_a = document.createElement('a')
            const s = document.createElement('strong')

            let parent = data[0].parent

            document.getElementById('comp').textContent = path

            
            listElement.innerHTML = '';
            
            upper_a.href = '#';
            upper_a.textContent = '↑ Вверх'+'\n'
            upper_a.onclick = function(){
                listFill(parent); 
                return false;
            }
            upper.style.marginBottom = '10px';
            s.appendChild(upper_a)
            upper.appendChild(s)
            listElement.appendChild(upper);

            data.slice(1).forEach(item => {
                const li = document.createElement('li');
                const a = document.createElement('a');

                if (item.dir){
                    const st = document.createElement('strong')
                    a.href = '#';
                    a.onclick = function(){
                        listFill(item.url); 
                        return false;
                    }
                    a.textContent = '📁 '+item.entry;
                    st.appendChild(a)
                    li.appendChild(st)
                } else {
                    a.href = '#';
                    a.onclick = function(){
                        filename = item.entry;
                        pdfView(item.url);
                        return false;
                    }
                    a.textContent = '📄 '+item.entry;
                    li.appendChild(a)
                }

                listElement.appendChild(li);
            });
            
        })
        .catch(error => {
            console.error('Ошибка', error);
        });
}

function pdfView(path){
    fetch('/view/'+path)
        .then(response => response.json())
        .then(data => {
            displayData(data)
        });
}


function savetojson(){
    const selectedTables = [];
    
    document.querySelectorAll('.table-checkbox:checked').forEach(checkbox => {
        const pageIndex = checkbox.getAttribute('data-page-index'); 
        const tableIndex = checkbox.getAttribute('data-table-index');  

        let table = checkbox.nextElementSibling;
        while (table && table.tagName !== 'TABLE') {
            table = table.nextElementSibling;
        }
        
        if (table) {
            const tableData = [];
            table.querySelectorAll('tr').forEach(row => {
                const rowData = [];
                row.querySelectorAll('td, th').forEach(cell => {
                    rowData.push(cell.textContent.trim());
                });
                if (rowData.length) tableData.push(rowData);
            });
            
            selectedTables.push({
                pageIndex: parseInt(pageIndex),
                tableIndex: parseInt(tableIndex),
                data: tableData
            });
        }
    });
    
    if (selectedTables.length === 0) {
        alert('Отметьте хотя бы одну таблицу!');
        return;
    }

    const table_data = {
        filename: filename,
        data: selectedTables,
    }

    const json = JSON.stringify(table_data, null, 2);
    // const blob = new Blob([json], { type: 'application/json' });
    // const link = document.createElement('a');
    // link.href = URL.createObjectURL(blob);  
    // link.download = filename+'.json';
    // link.click();
    // URL.revokeObjectURL(link.href);
    
    // console.log('Сохранено:', selectedTables);
    return json
};

async function getxml(){
    const json = savetojson();
    const response = await fetch('/post_xml', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: json
    });
    
    if (!response.ok) {
        const error = await response.json();
            throw new Error(error.error || 'Ошибка сервера');
        }

    const blob = await response.blob();
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = response.headers.get('X-Filename') || 'tables.xml';;
    link.click();
    URL.revokeObjectURL(link.href);
    
}
button.addEventListener('click', function(){
    button.disabled = true;
    listFill();
});

save.addEventListener('click', function(){
    getxml();
})
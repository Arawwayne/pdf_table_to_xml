import pdfplumber as p
import xml.etree.ElementTree as ET
import json as j    
from typing import List, Dict, Tuple
from pdfplumber.table import Table
from pdfplumber.page import Page
import re

table_settings = {
        "vertical_strategy":"lines",
        "horizontal_strategy":"lines",
        "edge_min_length":11, # уничтожает некоторые артефакты
        "snap_tolerance": 2,
        'join_tolerance':5,
        "text_x_tolerance": 2,    
        "text_y_tolerance": 15, # значение 5 помогает избавиться от \n в строках с индексовыми значениями
        "min_words_vertical": 1,   
    }


def table_row_col_mark(table: Table) -> Dict[str, List[float]]:
    """get table row col mark
        row mark by coord Y
        col mark by coord X

    Args:
        table (pdfplumber.table.Table): table object

    Returns:
        Dict[str,List[float]]: mark result
    """
    rows = table.rows
    rows_value = []
    cols_value = []
    for row in rows:
        for cell in row.cells:
            if cell is None:
                continue
            rows_value.append(cell[1])
            cols_value.append(cell[0])
    rows_value.append(row.bbox[3])
    cols_value.append(row.bbox[2])
    rows_value = sorted([round(x, 3) for x in set(rows_value)])
    cols_value = sorted([round(x, 3) for x in set(cols_value)])
    return {
        "rows": rows_value,
        "cols": cols_value,
    }

def check_merged(
    cell_bbox: Tuple[float, float, float, float],
    row_col_mark: Dict[str, List[float]],
) -> Tuple[int, int, int, int]:
    """check cell merged

    Args:
        cell_bbox (Tuple[float, float, float, float]): cell bbox
        row_col_mark (Dict[str, List[float]]): row col mark

    Returns:
        Tuple[int, int, int, int]: merged tuple(row_start,row_end,col_start,col_end)
    """
    cell = [round(x, 3) for x in cell_bbox]

    rows_y = row_col_mark["rows"]
    cols_x = row_col_mark["cols"]

    try:
        row_start = rows_y.index(cell[1])
        row_end = rows_y.index(cell[3]) - 1
        col_start = cols_x.index(cell[0])
        col_end = cols_x.index(cell[2]) - 1

        if not (row_end == row_start and col_end == col_start):
            return [row_start, row_end, col_start, col_end]

    except Exception as e:
        print("ОШИБКА ", e)
        return None
    return None

def get_merged(table) -> List[List[Tuple]]:
    merged_cells = []
    row_col_mark = table_row_col_mark(table)
    for row_index, row in enumerate(table.rows):
        merged_cells_row = []
        for col_index, cell in enumerate(row.cells):
            if cell is None:
                continue
            merged = check_merged(cell, row_col_mark)
            if not merged:
                continue
            merged_cells_row.append((cell, merged))
        merged_cells.append(merged_cells_row)
    return merged_cells

def get_tables(pdf_path, page_num=None):
    if page_num is None:
        pages_tables = []
        with p.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_tables = []
                for tabledata in page.find_tables(table_settings):
                    merged_cells = get_merged(tabledata)
                    table = tabledata.extract()
                    table = format(table, merged_cells, page)
                    page_tables.append(table)

                pages_tables.append(page_tables)
        return json_pages(pages_tables)
    else:
        page_tables = []
        with p.open(pdf_path) as pdf:
            page:Page = pdf.pages[page_num-1]
            a = page.find_table()
            a.extract()
            for tabledata in page.find_tables(table_settings):
                merged_cells = get_merged(tabledata)
                table = tabledata.extract()
                table = format(table, merged_cells, page)
                page_tables.append(table)
        return json_page(page_tables)
        
def get_tablesTEST(pdf_path, page_num=None):

    if page_num is None:
        pages_tables = []
        with p.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_tables = []
                for tabledata in page.find_tables(table_settings):
                    merged_cells = get_merged(tabledata)
                    table = tabledata.extract()
                    table = format(table, merged_cells, page)
                    page_tables.append(table)

                pages_tables.append(page_tables)
        return pages_tables
    else:
        page_tables = []
        with p.open(pdf_path) as pdf:
            page:Page = pdf.pages[page_num-1]
            a = page.find_table()
            a.extract()
            for tabledata in page.find_tables(table_settings):
                merged_cells = get_merged(tabledata)
                table = tabledata.extract()
                table = format(table, merged_cells, page)
                page_tables.append(table)
        return page_tables


def format(table, merged_cells, page:Page):
    row1, row2, col1, col2 = 0, 1, 2, 3
    new_table = create_table(len(table), len(table[0]))
    for row_index, row in enumerate(table):
        i = 0
        for cell_index, cell in enumerate(row):
            cell_text = False
            if merged_cells[row_index]:
                try:
                    cell_text = page.within_bbox(merged_cells[row_index][i][0]).extract_text()
                except:
                    pass
            if cell == cell_text:
                text = ''
                merged_rows1 = merged_cells[row_index][i][1][row1]
                merged_rows2 = merged_cells[row_index][i][1][row2]
                merged_cols1 = merged_cells[row_index][i][1][col1]
                merged_cols2 = merged_cells[row_index][i][1][col2]
                for m_rows in range(merged_rows1, merged_rows2+1):
                    for m_cols in range(merged_cols1, merged_cols2+1):
                        new_table[m_rows][m_cols] = cell.replace('\n', ' ')
                #         text += cell.replace('\n', ' ')
                # for m_rows in range(merged_rows1, merged_rows2+1):
                #     for m_cols in range(merged_cols1, merged_cols2+1):
                #         new_table[m_rows][m_cols] = text
                
                i += 1
            elif cell is None:
                continue
            else:
                new_table[row_index][cell_index] = cell.replace('\n', ' ')           
    return new_table


def create_table(len_table, len_row):
    new_table = [[None for _ in range(len_row)] for _ in range(len_table)]
    return new_table


def skip(spans, idx):
    for span in spans[:len(spans)-1]: # потому что в конце стоит номер строки
        if idx in span:
            return True
    else:
        return False

def colspan_page_cords(page: List[Table], all_tables):
    """Способ через координаты, который придумал сам. Возможно самый брут-форсный, который вообще есть"""
    X0, Y0, X1, Y1 = 0, 1, 2, 3
    colspans = []
    
    for i in range(len(page)):
        table_data:Table = page[i] 
        #table = all_tables[i]

        for i_row, row_data in enumerate(table_data.rows):
            colspan_row = []
            
            if i_row != len(table_data.rows)-1:

                for i_cell, cell_curr in enumerate(row_data.cells):
                    if skip(colspan_row, i_cell):
                        continue

                    if i_cell != len(row_data.cells)-1:
                    
                        cell_right = row_data.cells[i_cell+1]

                        if cell_right is None: 
                        # Нужно поменять эту штуку так, чтобы она срабатывала только тогда, 
                        # когда в объединённой ячейке среди трёх обычных ячеек находилось только одной значение
                            cell_lower = table_data.rows[i_row + 1].cells[i_cell]

                            cords1 = cell_curr if cell_curr is not None else (0, 0, 0, 0)
                            cords2 = cell_lower if cell_lower is not None else (0, 0, 0, 0)

                            if cords1[X1] > cords2[X1] and cords1[Y1] == cords2[Y0]:
                                colspan_cols = set()

                                while (i_cell < len(row_data.cells) and
                                    cords1[X1] >= cords2[X1] and
                                    cords1[Y1] == cords2[Y0]):

                                    colspan_cols.add(i_cell)

                                    i_cell += 1
                                    if i_row + 1 >= len(table_data.rows):
                                        break

                                    current_row = table_data.rows[i_row + 1]
                                    if i_cell >= len(current_row.cells):
                                        break

                                    cell_lower = current_row.cells[i_cell]
                                    cords2 = cell_lower

                                    if cell_lower is None:
                                        break

                                colspan_row.append(colspan_cols)
                if colspan_row:
                    colspan_row.append(i_row)
                    colspans.append(colspan_row)
            
    return colspans





def json_exp_page(tables):
    json_file = dict()
    for i, table in enumerate(tables):
        json_file[f'Table {i}'] = table

    with open('data.json', 'w', encoding='utf-8') as f:
        json_file = j.dump(json_file, f, ensure_ascii=False)
    print('Успех!')

def json_exp_pages(pages):
    json_file = dict()
    for i, page in enumerate(pages):
        if page:
            json_file[f'Page {i+1}'] = dict()
        else:
            continue
        for n, table in enumerate(page):
            if table:
                json_file[f'Page {i+1}'][f'Table {n}'] = table
            else: 
                continue

    with open('data.json', 'w', encoding='utf-8') as f:
        json_file = j.dump(json_file, f, indent=1, ensure_ascii=False)
    print('Успех!')


def json_page(tables):
    json_file = dict()
    for i, table in enumerate(tables):
        json_file[f'Table {i+1}'] = table

    json_file = j.dumps(json_file, indent=1, ensure_ascii=False)
    print('Успех!')
    return json_file

def json_pages(pages):
    data = list()
    json_file = dict()
    for i, page in enumerate(pages):
        if page:
            json_file[f'Page {i+1}'] = dict()
        else:
            continue
        for n, table in enumerate(page):
            if table:
                json_file[f'Page {i+1}'][f'Table {n+1}'] = table
            else: 
                continue



    json_file = j.dumps(json_file, indent=1, ensure_ascii=False)
    print('Успех!')
    return json_file


def print_page(tables):
    for i, table in enumerate(tables):
        print(f'Таблица {i+1}:')
        for rows in table:
            print(rows)
        print('—' * 30)

def print_pages(tables):
    for i, table in enumerate(tables):
        if table:
            print(f'Страница {i+1}:')
        else:
            continue
        for n, rows in enumerate(table):
            if rows:
                print(f'Таблица {n+1}:')
                for row in rows:
                    print(row)
            else:
                continue
            
        print('—'*100)

# def print_pages(tables):
#     for i, table in enumerate(tables):
#         print(f'Страница {i+1}:')
#         for n, rows in enumerate(table):
#             print(f'Таблица {n+1}:')
#             for row in rows:
#                 print(row)

#         print('—'*100)


def to_xml(tables):
    root = ET.Element("Tables")
    
    for table_data in tables:
        table_elem = ET.SubElement(root, "Table", name=table_data["name"])

        # Тут нужно написать код для создания строк для таблиц

    tree = ET.ElementTree(root)
    tree.write("output.xml", encoding="utf-8", xml_declaration=True)


def main():
    pdf_path = 'lol.pdf' #str(input("Введите путь к файлу: "))
    page_num = 5 #int(input("Введите номер страницы (если нужны все, то 0): "))

    if pdf_path == '0':
        return
    
    if page_num == 0:
        tables = get_tablesTEST(pdf_path)
        #tables = format(tables)
        print_pages(tables)
        #json_exp_pages(tables)
    else:
        tables = get_tablesTEST(pdf_path, page_num)
        #tables = format(tables)
        print_page(tables)
        #json_page(tables)


if __name__ == '__main__':
    main()
from flask import Flask, render_template, request, redirect, url_for, jsonify
from tkinter import filedialog, Tk
import os

from main import get_tables

app = Flask(__name__)

def select_folder():
    try:
        root = Tk()
        root.withdraw()
        path = filedialog.askdirectory()
        root.destroy()
        return path
    except:
        return None


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_folder', defaults={'path': None})
@app.route('/get_folder/<path:path>')
def get_folder(path):
    if path is None: 
        path = select_folder()
    try:
        entries = os.listdir(path) 
        entries = [entry for entry in entries if os.path.isdir(f'{path}/{entry}') or entry.endswith('.pdf')]
    except OSError:
        print('Не получилось получить каталог')
        return jsonify({'error': 'Не получилось получить каталог'}), 404

    entries.sort(key=lambda e: (not os.path.isdir(os.path.join(path, e)), e.lower()))
    entries_list = list()
    entries_list.append({'parent': os.path.dirname(path)})
    for entry in entries:
        entries_list.append({
            "entry": entry,
            "path": path,
            'url': f'{path}/{entry}',
            "dir": os.path.isdir(f'{path}/{entry}'),
        })
    
    return jsonify(entries_list)

@app.route('/view', defaults={'path': None})
@app.route('/view/<path:path>')
def pdf(path):
    json_data = get_tables(path)

    return json_data

if __name__ == "__main__":
    app.run(debug=True)
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3, os, datetime

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, 'inventory.db')

app = Flask(__name__)
app.secret_key = 'cambiar-por-una-clave-secreta'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return redirect(url_for('loans'))

# ===================== Employees =====================
@app.route('/employees')
def employees():
    conn = get_db_connection()
    employees = conn.execute('SELECT * FROM employees ORDER BY name').fetchall()
    conn.close()
    return render_template('employees.html', employees=employees)

@app.route('/employees/add', methods=['POST'])
def add_employee():
    name = request.form.get('name','').strip()
    role = request.form.get('role','').strip()
    if not name:
        flash('El nombre es obligatorio.', 'danger')
        return redirect(url_for('employees'))
    conn = get_db_connection()
    conn.execute('INSERT INTO employees (name, role) VALUES (?, ?)', (name, role))
    conn.commit()
    conn.close()
    flash('Empleado agregado.', 'success')
    return redirect(url_for('employees'))

@app.route('/employees/edit/<int:emp_id>', methods=['GET','POST'])
def edit_employee(emp_id):
    conn = get_db_connection()
    if request.method == 'GET':
        emp = conn.execute('SELECT * FROM employees WHERE id = ?', (emp_id,)).fetchone()
        conn.close()
        if not emp:
            flash('Empleado no encontrado.', 'danger')
            return redirect(url_for('employees'))
        return render_template('employee_edit.html', emp=emp)
    else:
        name = request.form.get('name','').strip()
        role = request.form.get('role','').strip()
        if not name:
            flash('El nombre es obligatorio.', 'danger')
            return redirect(url_for('employees'))
        conn.execute('UPDATE employees SET name = ?, role = ? WHERE id = ?', (name, role, emp_id))
        conn.commit()
        conn.close()
        flash('Empleado actualizado.', 'success')
        return redirect(url_for('employees'))

@app.route('/employees/delete/<int:emp_id>', methods=['POST'])
def delete_employee(emp_id):
    conn = get_db_connection()
    pending = conn.execute("SELECT COUNT(*) as c FROM loans WHERE employee_id = ? AND status IN ('pendiente','parcial')", (emp_id,)).fetchone()['c']
    if pending > 0:
        conn.close()
        flash('No se puede eliminar: el empleado tiene préstamos pendientes o parciales.', 'danger')
        return redirect(url_for('employees'))
    conn.execute('DELETE FROM employees WHERE id = ?', (emp_id,))
    conn.commit()
    conn.close()
    flash('Empleado eliminado.', 'success')
    return redirect(url_for('employees'))

# ===================== Tools =====================
@app.route('/tools')
def tools():
    conn = get_db_connection()
    tools = conn.execute('SELECT * FROM tools ORDER BY name').fetchall()
    conn.close()
    return render_template('tools.html', tools=tools)

@app.route('/tools/add', methods=['POST'])
def add_tool():
    name = request.form.get('name','').strip()
    stock = int(request.form.get('stock',0))
    if not name:
        flash('El nombre de la herramienta es obligatorio.', 'danger')
        return redirect(url_for('tools'))
    conn = get_db_connection()
    conn.execute('INSERT INTO tools (name, stock) VALUES (?, ?)', (name, stock))
    conn.commit()
    conn.close()
    flash('Herramienta agregada.', 'success')
    return redirect(url_for('tools'))

@app.route('/tools/edit/<int:tool_id>', methods=['GET','POST'])
def edit_tool(tool_id):
    conn = get_db_connection()
    if request.method == 'GET':
        t = conn.execute('SELECT * FROM tools WHERE id = ?', (tool_id,)).fetchone()
        conn.close()
        if not t:
            flash('Herramienta no encontrada.', 'danger')
            return redirect(url_for('tools'))
        return render_template('tool_edit.html', t=t)
    else:
        name = request.form.get('name','').strip()
        stock = int(request.form.get('stock',0))
        if not name:
            flash('Nombre requerido.', 'danger')
            return redirect(url_for('tools'))
        conn.execute('UPDATE tools SET name = ?, stock = ? WHERE id = ?', (name, stock, tool_id))
        conn.commit()
        conn.close()
        flash('Herramienta actualizada.', 'success')
        return redirect(url_for('tools'))

@app.route('/tools/delete/<int:tool_id>', methods=['POST'])
def delete_tool(tool_id):
    conn = get_db_connection()
    used = conn.execute('SELECT COUNT(*) as c FROM loan_items WHERE tool_id = ?', (tool_id,)).fetchone()['c']
    if used > 0:
        conn.close()
        flash('No se puede eliminar: la herramienta está en el historial de préstamos.', 'danger')
        return redirect(url_for('tools'))
    conn.execute('DELETE FROM tools WHERE id = ?', (tool_id,))
    conn.commit()
    conn.close()
    flash('Herramienta eliminada.', 'success')
    return redirect(url_for('tools'))

# ===================== Loans =====================
@app.route('/loans')
def loans():
    conn = get_db_connection()
    loans = conn.execute("""
        SELECT l.*, e.name as employee_name FROM loans l
        JOIN employees e ON l.employee_id = e.id
        WHERE l.status IN ('pendiente','parcial')
        ORDER BY l.date DESC
    """).fetchall()
    loans_with_details = []
    for l in loans:
        items = conn.execute('SELECT li.*, t.name as tool_name FROM loan_items li JOIN tools t ON li.tool_id = t.id WHERE li.loan_id = ?', (l['id'],)).fetchall()
        loans_with_details.append((l, items))
    tools = conn.execute('SELECT * FROM tools ORDER BY name').fetchall()
    employees = conn.execute('SELECT * FROM employees ORDER BY name').fetchall()
    conn.close()
    return render_template('loans.html', loans=loans_with_details, tools=tools, employees=employees)

@app.route('/history')
def history():
    conn = get_db_connection()
    loans = conn.execute("""
        SELECT l.*, e.name as employee_name FROM loans l
        JOIN employees e ON l.employee_id = e.id
        WHERE l.status = 'completo'
        ORDER BY l.date DESC
    """).fetchall()
    loans_with_details = []
    for l in loans:
        items = conn.execute('SELECT li.*, t.name as tool_name FROM loan_items li JOIN tools t ON li.tool_id = t.id WHERE li.loan_id = ?', (l['id'],)).fetchall()
        loans_with_details.append((l, items))
    conn.close()
    return render_template('history.html', loans=loans_with_details)

@app.route('/loans/add', methods=['POST'])
def add_loan():
    try:
        employee_id = int(request.form.get('employee_id'))
    except:
        flash('Debe seleccionar un empleado.', 'danger')
        return redirect(url_for('loans'))

    tool_ids = request.form.getlist('tool_id[]')
    quantities = request.form.getlist('quantity[]')

    if not tool_ids or not quantities or len(tool_ids) != len(quantities):
        flash('Debe seleccionar al menos una herramienta y cantidad.', 'danger')
        return redirect(url_for('loans'))

    entries = []
    conn = get_db_connection()
    cur = conn.cursor()

    for tid, q in zip(tool_ids, quantities):
        try:
            tid_i = int(tid)
            q_i = int(q)
        except:
            conn.close()
            flash('Valores inválidos en herramientas o cantidades.', 'danger')
            return redirect(url_for('loans'))

        if q_i <= 0:
            conn.close()
            flash('La cantidad debe ser mayor a 0.', 'danger')
            return redirect(url_for('loans'))

        tool = cur.execute('SELECT * FROM tools WHERE id = ?', (tid_i,)).fetchone()
        if not tool:
            conn.close()
            flash('Herramienta no encontrada.', 'danger')
            return redirect(url_for('loans'))

        if tool['stock'] < q_i:
            conn.close()
            flash(f'Stock insuficiente para {tool["name"]} (solicitado {q_i}, disponible {tool["stock"]}).', 'danger')
            return redirect(url_for('loans'))

        entries.append((tid_i, q_i))

    date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cur.execute('INSERT INTO loans (employee_id, date, status) VALUES (?, ?, ?)', (employee_id, date, 'pendiente'))
    loan_id = cur.lastrowid

    for tid_i, q_i in entries:
        cur.execute('INSERT INTO loan_items (loan_id, tool_id, quantity, returned) VALUES (?, ?, ?, ?)', (loan_id, tid_i, q_i, 0))
        cur.execute('UPDATE tools SET stock = stock - ? WHERE id = ?', (q_i, tid_i))

    conn.commit()
    conn.close()
    flash('Préstamo registrado.', 'success')
    return redirect(url_for('loans'))

# ===================== Loan Detail / Return =====================
@app.route('/loan/<int:loan_id>', methods=['GET','POST'])
def loan_detail(loan_id):
    conn = get_db_connection()
    cur = conn.cursor()
    loan = cur.execute(
        'SELECT l.*, e.name as employee_name FROM loans l JOIN employees e ON l.employee_id = e.id WHERE l.id = ?',
        (loan_id,)
    ).fetchone()
    if not loan:
        conn.close()
        flash('Préstamo no encontrado.', 'danger')
        return redirect(url_for('loans'))

    if request.method == 'GET':
        items = cur.execute(
            'SELECT li.*, t.name as tool_name FROM loan_items li JOIN tools t ON li.tool_id = t.id WHERE li.loan_id = ?',
            (loan_id,)
        ).fetchall()
        conn.close()
        return render_template('loan_detail.html', loan=loan, items=items)
    else:
        returned_any = False
        for key, val in request.form.items():
            if key.startswith('return_'):
                item_id = int(key.split('_',1)[1])
                try:
                    ret_qty = int(val)
                except:
                    ret_qty = 0
                if ret_qty <= 0:
                    continue
                row = cur.execute('SELECT * FROM loan_items WHERE id = ?', (item_id,)).fetchone()
                if not row:
                    continue
                can_return = row['quantity'] - row['returned']
                to_return = min(ret_qty, can_return)
                if to_return <= 0:
                    continue
                cur.execute('UPDATE loan_items SET returned = returned + ? WHERE id = ?', (to_return, item_id))
                cur.execute('UPDATE tools SET stock = stock + ? WHERE id = ?', (to_return, row['tool_id']))
                returned_any = True

        # Recalcular estado del préstamo
        items_after = cur.execute('SELECT * FROM loan_items WHERE loan_id = ?', (loan_id,)).fetchall()
        all_returned = all(it['returned'] >= it['quantity'] for it in items_after)
        any_returned = any(it['returned'] > 0 for it in items_after)

        if all_returned:
            status = 'completo'
        elif any_returned:
            status = 'parcial'
        else:
            status = 'pendiente'

        cur.execute('UPDATE loans SET status = ? WHERE id = ?', (status, loan_id))
        conn.commit()
        conn.close()

        if returned_any:
            flash('Devoluciones registradas.', 'success')
        else:
            flash('No se registró ninguna devolución.', 'info')
        return redirect(url_for('loans'))

# ===================== Loan Print =====================
@app.route('/loan/print/<int:loan_id>')
def loan_print(loan_id):
    conn = get_db_connection()
    loan = conn.execute('SELECT l.*, e.name as employee_name FROM loans l JOIN employees e ON l.employee_id = e.id WHERE l.id = ?', (loan_id,)).fetchone()
    if not loan:
        conn.close()
        flash('Préstamo no encontrado.', 'danger')
        return redirect(url_for('loans'))
    items = conn.execute('SELECT li.*, t.name as tool_name FROM loan_items li JOIN tools t ON li.tool_id = t.id WHERE li.loan_id = ?', (loan_id,)).fetchall()
    conn.close()
    return render_template('loan_print.html', loan=loan, items=items)

# ===================== Main =====================
if __name__ == '__main__':
    if not os.path.exists(DB_PATH):
        print('Base de datos no encontrada. Ejecuta init_db.py para crearla.')
    app.run(debug=True, host='0.0.0.0', port=5000)

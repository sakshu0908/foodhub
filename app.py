from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# In-memory storage for orders
orders = []
order_id_counter = 1

# Home / Welcome page
@app.route('/')
def welcome():
    return render_template('welcome.html')

# Login page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Capture username/email/profession if needed
        return redirect(url_for('menu'))
    return render_template('login.html')

# Menu page
@app.route('/menu', methods=['GET', 'POST'])
def menu():
    global order_id_counter
    if request.method == 'POST':
        # Get quantities
        puranpoli = int(request.form.get('puranpoli', 0))
        misalpav = int(request.form.get('misalpav', 0))
        shrikhand = int(request.form.get('shrikhand', 0))
        modak = int(request.form.get('modak', 0))
        total = puranpoli*100 + misalpav*80 + shrikhand*110 + modak*90

        # Save order in memory
        order = {
            'id': order_id_counter,
            'puranpoli': puranpoli,
            'misalpav': misalpav,
            'shrikhand': shrikhand,
            'modak': modak,
            'total': total,
            'payment_method': None
        }
        orders.append(order)
        order_id_counter += 1

        return redirect(url_for('bill', order_id=order['id']))

    # If editing, prefill values
    order_id = request.args.get('order_id')
    prefill = None
    if order_id:
        order_id = int(order_id)
        prefill = next((o for o in orders if o['id'] == order_id), None)

    return render_template('menu.html', order=prefill)

# Bill page
@app.route('/bill/<int:order_id>')
def bill(order_id):
    order = next((o for o in orders if o['id'] == order_id), None)
    if order:
        return render_template('bill.html', order=order)
    return "Order not found", 404

# Edit order
@app.route('/edit/<int:order_id>', methods=['GET', 'POST'])
def edit_order(order_id):
    order = next((o for o in orders if o['id'] == order_id), None)
    if not order:
        return "Order not found", 404

    if request.method == 'POST':
        # Update quantities
        order['puranpoli'] = int(request.form.get('puranpoli', 0))
        order['misalpav'] = int(request.form.get('misalpav', 0))
        order['shrikhand'] = int(request.form.get('shrikhand', 0))
        order['modak'] = int(request.form.get('modak', 0))
        order['total'] = order['puranpoli']*100 + order['misalpav']*80 + order['shrikhand']*110 + order['modak']*90
        return redirect(url_for('bill', order_id=order_id))

    # Prefill menu page
    return redirect(url_for('menu', order_id=order_id))

# Delete order
@app.route('/delete/<int:order_id>')
def delete_order(order_id):
    global orders
    orders = [o for o in orders if o['id'] != order_id]
    return redirect(url_for('welcome'))

# Payment route
@app.route('/pay/<int:order_id>', methods=['POST'])
def pay(order_id):
    payment_method = request.form.get('payment_method')
    if not payment_method:
        return "Please select a payment method", 400

    order = next((o for o in orders if o['id'] == order_id), None)
    if not order:
        return "Order not found", 404

    order['payment_method'] = payment_method

    if payment_method == "cash":
        return render_template('payment_success.html', order=order, method="Cash")
    elif payment_method == "upi":
        return render_template('upi_payment.html', order=order)
    else:
        return "Invalid payment method", 400

# Optional debug route
@app.route('/test')
def test():
    return "Flask is running without MySQL and Payment enabled!"

if __name__ == '__main__':
    app.run(debug=True)
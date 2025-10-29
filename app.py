




















from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

# from dotenv import load_dotenv
# load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///airport.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'devkey123')

db = SQLAlchemy(app)

# =======================
# MODELS
# =======================

class Flight(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    flight_number = db.Column(db.String(20), nullable=False)
    origin = db.Column(db.String(50), nullable=False)
    destination = db.Column(db.String(50), nullable=False)
    departure_time = db.Column(db.String(50), nullable=False)
    arrival_time = db.Column(db.String(50), nullable=False)
    capacity = db.Column(db.Integer, default=0)

class Passenger(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    passport = db.Column(db.String(50), nullable=False, unique=True)
    contact = db.Column(db.String(50))

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    passenger_id = db.Column(db.Integer, db.ForeignKey('passenger.id'), nullable=False)
    flight_id = db.Column(db.Integer, db.ForeignKey('flight.id'), nullable=False)
    seat = db.Column(db.String(10))
    ticket_class = db.Column(db.String(20), default='Economy')  # 🆕 Added
    status = db.Column(db.String(20), default='CONFIRMED')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    passenger = db.relationship('Passenger', backref=db.backref('bookings', lazy=True))
    flight = db.relationship('Flight', backref=db.backref('bookings', lazy=True))


# =======================
# ROUTES
# =======================

@app.route('/')
def index():
    flights = Flight.query.all()
    passengers = Passenger.query.all()
    bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    return render_template('index.html', flights=flights, passengers=passengers, bookings=bookings)


# -----------------------
# FLIGHT CRUD
# -----------------------
@app.route('/flights/new', methods=['GET', 'POST'])
def new_flight():
    if request.method == 'POST':
        f = Flight(
            flight_number=request.form['flight_number'],
            origin=request.form['origin'],
            destination=request.form['destination'],
            departure_time=request.form['departure_time'],
            arrival_time=request.form['arrival_time'],
            capacity=int(request.form.get('capacity') or 0)
        )
        db.session.add(f)
        db.session.commit()
        flash('Flight created.')
        return redirect(url_for('index'))
    return render_template('flight_form.html', action='Create', flight=None)


@app.route('/flights/<int:id>/edit', methods=['GET', 'POST'])
def edit_flight(id):
    f = Flight.query.get_or_404(id)
    if request.method == 'POST':
        f.flight_number = request.form['flight_number']
        f.origin = request.form['origin']
        f.destination = request.form['destination']
        f.departure_time = request.form['departure_time']
        f.arrival_time = request.form['arrival_time']
        f.capacity = int(request.form.get('capacity') or 0)
        db.session.commit()
        flash('Flight updated.')
        return redirect(url_for('index'))
    return render_template('flight_form.html', action='Edit', flight=f)


@app.route('/flights/<int:id>/delete', methods=['POST'])
def delete_flight(id):
    f = Flight.query.get_or_404(id)
    db.session.delete(f)
    db.session.commit()
    flash('Flight deleted.')
    return redirect(url_for('index'))


# -----------------------
# PASSENGER CRUD
# -----------------------
@app.route('/passengers/new', methods=['GET', 'POST'])
def new_passenger():
    if request.method == 'POST':
        p = Passenger(
            name=request.form['name'],
            passport=request.form['passport'],
            contact=request.form.get('contact')
        )
        db.session.add(p)
        db.session.commit()
        flash('Passenger added.')
        return redirect(url_for('index'))
    return render_template('passenger_form.html', action='Create', passenger=None)


@app.route('/passengers/<int:id>/edit', methods=['GET', 'POST'])
def edit_passenger(id):
    p = Passenger.query.get_or_404(id)
    if request.method == 'POST':
        p.name = request.form['name']
        p.passport = request.form['passport']
        p.contact = request.form.get('contact')
        db.session.commit()
        flash('Passenger updated.')
        return redirect(url_for('index'))
    return render_template('passenger_form.html', action='Edit', passenger=p)


@app.route('/passengers/<int:id>/delete', methods=['POST'])
def delete_passenger(id):
    p = Passenger.query.get_or_404(id)
    db.session.delete(p)
    db.session.commit()
    flash('Passenger removed.')
    return redirect(url_for('index'))


# -----------------------
# BOOKING CRUD (+ Duplicate)
# -----------------------
@app.route('/bookings/new', methods=['GET', 'POST'])
def new_booking():
    flights = Flight.query.all()
    passengers = Passenger.query.all()
    if request.method == 'POST':
        b = Booking(
            passenger_id=int(request.form['passenger_id']),
            flight_id=int(request.form['flight_id']),
            seat=request.form.get('seat'),
            ticket_class=request.form.get('ticket_class', 'Economy'),
            status=request.form.get('status') or 'CONFIRMED'
        )
        db.session.add(b)
        db.session.commit()
        flash('Booking created.')
        return redirect(url_for('index'))
    return render_template('booking_form.html', action='Create', booking=None, flights=flights, passengers=passengers)


@app.route('/bookings/<int:id>/edit', methods=['GET', 'POST'])
def edit_booking(id):
    b = Booking.query.get_or_404(id)
    flights = Flight.query.all()
    passengers = Passenger.query.all()
    if request.method == 'POST':
        b.passenger_id = int(request.form['passenger_id'])
        b.flight_id = int(request.form['flight_id'])
        b.seat = request.form.get('seat')
        b.ticket_class = request.form.get('ticket_class', 'Economy')
        b.status = request.form.get('status') or 'CONFIRMED'
        db.session.commit()
        flash('Booking updated.')
        return redirect(url_for('index'))
    return render_template('booking_form.html', action='Edit', booking=b, flights=flights, passengers=passengers)


@app.route('/bookings/<int:id>/delete', methods=['POST'])
def delete_booking(id):
    b = Booking.query.get_or_404(id)
    db.session.delete(b)
    db.session.commit()
    flash('Booking deleted.')
    return redirect(url_for('index'))


@app.route('/bookings/<int:id>/duplicate', methods=['POST'])
def duplicate_booking(id):
    b = Booking.query.get_or_404(id)
    dup = Booking(
        passenger_id=b.passenger_id,
        flight_id=b.flight_id,
        seat=b.seat,
        ticket_class=b.ticket_class,
        status=b.status
    )
    db.session.add(dup)
    db.session.commit()
    flash('Booking duplicated.')
    return redirect(url_for('index'))


# -----------------------
# DETAILS
# -----------------------
@app.route('/flights/<int:id>')
def flight_details(id):
    f = Flight.query.get_or_404(id)
    return render_template('flight_details.html', flight=f)


@app.route('/passengers/<int:id>')
def passenger_details(id):
    p = Passenger.query.get_or_404(id)
    return render_template('passenger_details.html', passenger=p)


# -----------------------
# INITIALIZE DATABASE
# -----------------------
@app.cli.command('initdb')
def initdb():
    db.create_all()

    # Add sample flights if table is empty
    if Flight.query.count() == 0:
        f1 = Flight(
            flight_number='AI101',
            origin='New Delhi',
            destination='Mumbai',
            departure_time='2025-11-01 09:00',
            arrival_time='2025-11-01 11:00',
            capacity=180
        )
        f2 = Flight(
            flight_number='SG202',
            origin='Mumbai',
            destination='Bengaluru',
            departure_time='2025-11-02 14:30',
            arrival_time='2025-11-02 16:00',
            capacity=150
        )
        db.session.add_all([f1, f2])

    # Add sample passengers if table is empty
    if Passenger.query.count() == 0:
        p1 = Passenger(name='Alice Kumar', passport='P1234567', contact='alice@example.com')
        p2 = Passenger(name='Ravi Sharma', passport='P2345678', contact='ravi@example.com')
        db.session.add_all([p1, p2])

    db.session.commit()
    print('✅ Initialized database and sample data.')



# -----------------------
# RUN APP
# -----------------------
if __name__ == '__main__':
    app.run(debug=True, port=5000)

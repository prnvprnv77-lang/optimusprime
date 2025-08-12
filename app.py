from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)

# Fixed MongoDB connection string (remove extra quotes and add recommended options)
try:
    client = MongoClient(
        "mongodb+srv://prnvprnv:tn10ad7527@prnv.4tdnzcc.mongodb.net/?retryWrites=true&w=majority"
    )
    db = client.crm_db
    contacts_collection = db.contacts
except Exception as e:
    print("MongoDB connection failed:", e)
    exit(1)

@app.route('/')
def index():
    contacts = list(contacts_collection.find())
    return render_template('index.html', contacts=contacts)

@app.route('/add_contact', methods=['POST'])
def add_contact():
    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')

    if not name:
        return "Name is required", 400

    contact = {
        "name": name,
        "email": email,
        "phone": phone,
        "interactions": [],
        "leads": []
    }
    contacts_collection.insert_one(contact)
    return redirect(url_for('index'))

@app.route('/add_interaction/<contact_id>', methods=['POST'])
def add_interaction(contact_id):
    date = request.form.get('interaction_date')
    notes = request.form.get('interaction_notes')

    contacts_collection.update_one(
        {"_id": ObjectId(contact_id)},
        {"$push": {"interactions": {"date": date, "notes": notes}}}
    )
    return redirect(url_for('index'))

@app.route('/add_lead/<contact_id>', methods=['POST'])
def add_lead(contact_id):
    lead_detail = request.form.get('lead_detail')
    lead_date = request.form.get('lead_date')

    contacts_collection.update_one(
        {"_id": ObjectId(contact_id)},
        {"$push": {"leads": {"leadDetail": lead_detail, "date": lead_date}}}
    )
    return redirect(url_for('index'))

@app.route('/delete_contact/<contact_id>', methods=['POST'])
def delete_contact(contact_id):
    contacts_collection.delete_one({"_id": ObjectId(contact_id)})
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run(debug=True)
